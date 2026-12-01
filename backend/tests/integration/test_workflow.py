from unittest.mock import MagicMock

import pytest

from app.api.schemas.graph import (
    NodeStatus
)

from app.api.schemas.inference import (
    ExecutionConstraints,
    ExecutionStatus,
    InferenceRequest,
    TokenUsage
)

from app.core.config import Settings

from app.core.exceptions import (
    BudgetExceededError,
    NeuroRouteError,
    ProviderError
)

from app.models.base_provider import (
    ModelResponse
)

from app.models.registry import (
    build_registry
)

from app.workflow.executor import (
    GraphExecutor
)


def make_response(
    model_id="test-fast",
    content="Artificial intelligence is AI.",
    finish_reason="stop",
    include_usage=True
):

    return ModelResponse(

        model_id=model_id,

        provider="groq",

        content=content,

        token_usage=(

            TokenUsage(
                input_tokens=20,
                output_tokens=30,
                total_tokens=50
            )

            if include_usage

            else None
        ),

        latency_ms=10,

        finish_reason=finish_reason
    )


@pytest.fixture
def provider():

    provider = MagicMock()

    def generate(request):

        if request.messages[0].content.startswith(
            "You are a strict answer evaluator."
        ):
            return make_response(
                model_id=request.model_id,
                content='{"relevance": 1.0, "correctness": 1.0, "grounding": 1.0, "reasons": ["Answer is correct and supported"]}'
            )

        if "distributed architecture" in request.messages[-1].content:
            return make_response(
                model_id=request.model_id,
                content=(
                    "Use load balancing, horizontal scaling, "
                    "caching and fault-tolerant services."
                )
            )

        return make_response(
            model_id=request.model_id
        )

    provider.generate.side_effect = generate

    return provider


@pytest.fixture
def executor(provider):

    registry = build_registry(
        Settings(
            _env_file=None,
            FAST_MODEL_ID="test-fast",
            STRONG_MODEL_ID="test-strong"
        )
    )

    return GraphExecutor(
        provider=provider,
        registry=registry
    )


def test_simple_execution(executor):

    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    assert result.success

    assert result.status == ExecutionStatus.SUCCESS

    assert result.route == "FAST"

    assert result.answer


def test_strong_execution(executor):

    result = executor.execute(
        InferenceRequest(
            prompt=(
                "Design and optimize a "
                "distributed architecture."
            )
        )
    )

    assert result.success

    assert result.route == "STRONG"

    assert result.selected_model == "test-strong"


def test_success_skips_escalation(
    executor,
    provider
):

    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    provider.generate.assert_called_once()

    assert "escalation" in result.skipped_nodes

    assert (
        result.node_results["escalation"].status
        == NodeStatus.SKIPPED
    )


def test_verification_triggers_escalation(
    executor,
    provider
):

    provider.generate.side_effect = [

        make_response(
            model_id="test-fast",
            content="Incomplete answer",
            finish_reason="length"
        ),

        make_response(
            model_id="test-strong",
            content="Improved complete answer"
        )
    ]

    result = executor.execute(
        InferenceRequest(
            prompt="Explain machine learning."
        )
    )

    assert result.success

    assert result.selected_model == "test-strong"

    assert result.answer == (
        "Improved complete answer"
    )

    assert result.metrics.escalation_count == 1

    assert provider.generate.call_count == 2


def test_failed_final_verification(
    executor,
    provider
):

    provider.generate.side_effect = [

        make_response(
            model_id="test-fast",
            finish_reason="length"
        ),

        make_response(
            model_id="test-strong",
            finish_reason="length"
        )
    ]

    result = executor.execute(
        InferenceRequest(
            prompt="Explain machine learning."
        )
    )

    assert not result.success

    assert result.answer is None

    assert result.status == ExecutionStatus.FAILED


def test_escalation_disabled(
    executor,
    provider
):

    provider.generate.side_effect = None

    provider.generate.return_value = make_response(
        finish_reason="length"
    )

    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?",
            constraints=ExecutionConstraints(
                allow_escalation=False
            )
        )
    )

    assert not result.success

    assert result.metrics.escalation_count == 0

    assert provider.generate.call_count == 1


def test_usage_aggregation(
    executor,
    provider
):

    provider.generate.side_effect = [

        make_response(
            model_id="test-fast",
            finish_reason="length"
        ),

        make_response(
            model_id="test-strong"
        )
    ]

    result = executor.execute(
        InferenceRequest(
            prompt="Explain machine learning."
        )
    )

    usage = result.metrics.token_usage

    assert usage.input_tokens == 40

    assert usage.output_tokens == 60

    assert usage.total_tokens == 100


def test_cost_recorded(executor):

    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    assert result.metrics.estimated_cost_usd > 0

    assert result.metrics.latency_ms >= 0


def test_unknown_usage_preserved(
    executor,
    provider
):

    provider.generate.side_effect = None

    provider.generate.return_value = make_response(
        include_usage=False
    )

    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    assert result.success

    assert result.metrics.token_usage is None

    assert result.metrics.estimated_cost_usd is None


def test_retrieval_unavailable(
    executor,
    provider
):

    result = executor.execute(
        InferenceRequest(
            prompt="Summarize this report.",
            document_ids=["doc-1"]
        )
    )

    assert not result.success

    assert "vector_retrieval" in result.failed_nodes

    assert "keyword_retrieval" in result.failed_nodes

    provider.generate.assert_not_called()


def test_zero_budget(
    executor,
    provider
):

    with pytest.raises(BudgetExceededError):

        executor.execute(
            InferenceRequest(
                prompt="Explain AI.",
                constraints=ExecutionConstraints(
                    max_cost_usd=0
                )
            )
        )

    provider.generate.assert_not_called()


def test_transient_failure_retry(
    executor,
    provider,
    monkeypatch
):

    monkeypatch.setattr(
        "app.workflow.nodes.model_node.sleep",
        lambda seconds: None
    )

    provider.generate.side_effect = [

        ProviderError(
            "Groq request timed out"
        ),

        make_response()
    ]

    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?",
            constraints=ExecutionConstraints(
                allow_escalation=False
            )
        )
    )

    assert result.success

    assert result.metrics.retry_count == 1

    assert provider.generate.call_count == 2


def test_authentication_failure_no_retry(
    executor,
    provider
):

    provider.generate.side_effect = ProviderError(
        "Groq authentication failed"
    )

    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?",
            constraints=ExecutionConstraints(
                allow_escalation=False
            )
        )
    )

    assert not result.success

    assert result.metrics.retry_count == 0

    assert provider.generate.call_count == 1


def test_high_risk_verification_fails_closed(
    executor
):

    result = executor.execute(
        InferenceRequest(
            prompt="Give me legal advice."
        )
    )

    assert not result.success

    assert result.answer is None

    assert result.verification is not None

    assert not result.verification.passed


def test_invalid_graph_rejected(
    executor,
    provider
):

    request = InferenceRequest(
        prompt="What is AI?"
    )

    plan = executor.planner.plan(
        request
    )

    plan.entry_node = "invalid-entry"

    with pytest.raises(NeuroRouteError):

        executor.execute(
            request,
            plan=plan
        )

    provider.generate.assert_not_called()


def test_execution_graph_statuses(executor):

    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    statuses = {
        node["node_id"]: node["status"]
        for node in result.graph["nodes"]
    }

    assert statuses["start"] == "SUCCESS"

    assert statuses["primary_inference"] == "SUCCESS"

    assert statuses["verification"] == "SUCCESS"

    assert statuses["escalation"] == "SKIPPED"

    assert statuses["end"] == "SUCCESS"

def test_semantic_failure_triggers_escalation(
    executor,
    provider
):

    rejected_evaluation = (
        '{"relevance": 0.9, '
        '"correctness": 0.2, '
        '"grounding": 0.1, '
        '"reasons": ["Incorrect answer"]}'
    )

    accepted_evaluation = (
        '{"relevance": 1.0, '
        '"correctness": 1.0, '
        '"grounding": 1.0, '
        '"reasons": ["Corrected answer"]}'
    )

    from app.verification.semantic_verifier import (
        SemanticVerifier
    )

    from unittest.mock import patch

    provider.generate.side_effect = [

        make_response(
            model_id="test-fast",
            content="Incorrect answer"
        ),

        make_response(
            model_id="test-fast",
            content=rejected_evaluation
        ),

        make_response(
            model_id="test-strong",
            content="Corrected answer"
        ),

        make_response(
            model_id="test-fast",
            content=accepted_evaluation
        )
    ]

    with patch.object(
        SemanticVerifier,
        "requires_semantic_verification",
        return_value=True
    ):

        result = executor.execute(
            InferenceRequest(
                prompt="What is AI?"
            )
        )

    assert result.success

    assert result.selected_model == "test-strong"

    assert result.answer == "Corrected answer"

    assert result.verification.passed

    assert result.metrics.escalation_count == 1

    assert result.metrics.total_attempts == 4

    assert provider.generate.call_count == 4


def test_primary_failure_triggers_fallback(
    executor,
    provider
):

    provider.generate.side_effect = [

        ProviderError(
            "Groq API returned HTTP 400"
        ),

        make_response(
            model_id="test-strong",
            content="Recovered answer"
        )
    ]

    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    assert result.success

    assert result.selected_model == "test-strong"

    assert result.answer == "Recovered answer"

    assert result.metrics.escalation_count == 1

    assert result.metrics.total_attempts == 2

    assert provider.generate.call_count == 2


def test_fallback_failure_is_controlled(
    executor,
    provider
):

    provider.generate.side_effect = [

        ProviderError(
            "Groq API returned HTTP 400"
        ),

        ProviderError(
            "Groq API returned HTTP 400"
        )
    ]

    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    assert not result.success

    assert result.answer is None

    assert result.status == ExecutionStatus.FAILED

    assert result.metrics.escalation_count == 1

    assert provider.generate.call_count == 2


def test_provider_failure_without_fallback(
    executor,
    provider
):

    provider.generate.side_effect = ProviderError(
        "Groq API returned HTTP 400"
    )

    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?",

            constraints=ExecutionConstraints(
                allow_escalation=False
            )
        )
    )

    assert not result.success

    assert result.answer is None

    assert result.metrics.escalation_count == 0

    provider.generate.assert_called_once()