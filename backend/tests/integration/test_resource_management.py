from time import sleep
from unittest.mock import MagicMock

import pytest

from app.api.schemas.inference import (
    ExecutionConstraints,
    ExecutionStatus,
    InferenceRequest,
    TokenUsage
)
from app.core.config import Settings
from app.core.exceptions import (
    BudgetExceededError,
    ProviderError
)
from app.models.base_provider import ModelResponse
from app.models.registry import build_registry
from app.workflow.executor import GraphExecutor


def make_response(
    model_id="test-fast",
    input_tokens=100,
    output_tokens=100,
    finish_reason="stop",
    include_usage=True
):
    return ModelResponse(
        model_id=model_id,
        provider="groq",
        content="Artificial intelligence is AI.",
        token_usage=(
            TokenUsage(
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                total_tokens=input_tokens + output_tokens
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

    provider.generate.side_effect = (
        lambda request: make_response(
            model_id=request.model_id
        )
    )

    return provider


@pytest.fixture
def executor(provider):
    registry = build_registry(
        Settings(
            _env_file=None,
            FAST_MODEL_ID="test-fast",
            STRONG_MODEL_ID="test-strong",
            FAST_INPUT_PRICE_PER_MILLION=0.17,
            FAST_OUTPUT_PRICE_PER_MILLION=0.36,
            STRONG_INPUT_PRICE_PER_MILLION=0.33,
            STRONG_OUTPUT_PRICE_PER_MILLION=0.71
        )
    )

    return GraphExecutor(
        provider=provider,
        registry=registry
    )


def test_resource_metrics(executor):
    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    assert result.success
    assert result.metrics.total_attempts == 1

    assert result.metrics.accounted_cost_usd == (
        pytest.approx(0.000053)
    )

    assert result.metrics.remaining_budget_usd == (
        pytest.approx(0.009947)
    )

    assert not result.metrics.budget_exceeded
    assert not result.metrics.cost_uncertain


def test_retry_blocked_by_budget(
    executor,
    provider,
    monkeypatch
):
    monkeypatch.setattr(
        "app.workflow.nodes.model_node.sleep",
        lambda seconds: None
    )

    provider.generate.side_effect = ProviderError(
        "Groq request timed out"
    )

    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?",
            constraints=ExecutionConstraints(
                max_cost_usd=0.0005,
                allow_escalation=False
            )
        )
    )

    assert not result.success
    assert result.status == ExecutionStatus.BUDGET_EXCEEDED
    assert provider.generate.call_count == 1
    assert result.metrics.total_attempts == 1
    assert result.metrics.budget_exceeded


def test_successful_retry_accounting(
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
            prompt="What is AI?"
        )
    )

    assert result.success
    assert result.metrics.retry_count == 1
    assert result.metrics.total_attempts == 2
    assert result.metrics.cost_uncertain
    assert result.metrics.unknown_attempts == 1


def test_actual_usage_overrun(
    executor,
    provider
):
    provider.generate.side_effect = None

    provider.generate.return_value = make_response(
        input_tokens=1_000_000,
        output_tokens=100
    )

    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    assert not result.success
    assert result.status == ExecutionStatus.BUDGET_EXCEEDED
    assert result.metrics.budget_exceeded
    assert result.metrics.remaining_budget_usd == 0
    assert provider.generate.call_count == 1


def test_unknown_usage_blocks_escalation(
    executor,
    provider
):
    provider.generate.side_effect = None

    provider.generate.return_value = make_response(
        finish_reason="length",
        include_usage=False
    )

    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    assert not result.success
    assert result.status == ExecutionStatus.BUDGET_EXCEEDED
    assert provider.generate.call_count == 1
    assert result.metrics.cost_uncertain


def test_zero_budget_no_provider_call(
    executor,
    provider
):
    with pytest.raises(BudgetExceededError):
        executor.execute(
            InferenceRequest(
                prompt="What is AI?",
                constraints=ExecutionConstraints(
                    max_cost_usd=0
                )
            )
        )

    provider.generate.assert_not_called()


def test_provider_timeout_uses_remaining_time(
    executor,
    provider
):
    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?",
            constraints=ExecutionConstraints(
                max_latency_seconds=5
            )
        )
    )

    assert result.success

    model_request = provider.generate.call_args.args[0]

    assert 0 < model_request.timeout_seconds <= 5


def test_late_provider_response(
    executor,
    provider
):
    def late_response(request):
        sleep(
            request.timeout_seconds + 0.01
        )

        return make_response(
            model_id=request.model_id
        )

    provider.generate.side_effect = late_response

    result = executor.execute(
        InferenceRequest(
            prompt="What is AI?",
            constraints=ExecutionConstraints(
                max_latency_seconds=0.5,
                allow_escalation=False
            )
        )
    )

    assert not result.success
    assert result.metrics.deadline_exceeded
    assert result.answer is None


def test_separate_execution_budgets(executor):
    request = InferenceRequest(
        prompt="What is AI?"
    )

    first = executor.execute(request)
    second = executor.execute(request)

    assert first.execution_id != second.execution_id
    assert first.metrics.total_attempts == 1
    assert second.metrics.total_attempts == 1

    assert first.metrics.accounted_cost_usd == (
        pytest.approx(
            second.metrics.accounted_cost_usd
        )
    )


def test_escalation_shared_budget(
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

    assert result.success
    assert result.metrics.total_attempts == 2
    assert result.metrics.escalation_count == 1

    assert result.metrics.accounted_cost_usd == (
        pytest.approx(0.000157)
    )