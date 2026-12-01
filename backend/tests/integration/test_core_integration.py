from unittest.mock import MagicMock

import pytest

from app.api.schemas.inference import TokenUsage
from app.core.config import Settings
from app.core.exceptions import ProviderError
from app.models.base_provider import ModelResponse
from app.models.registry import build_registry
from app.services.inference_service import (
    InferenceService,
    get_inference_service
)
from app.workflow.executor import GraphExecutor


def make_response(
    model_id="test-fast",
    content="Artificial intelligence is AI.",
    finish_reason="stop",
    input_tokens=100,
    output_tokens=100
):
    return ModelResponse(
        model_id=model_id,
        provider="groq",
        content=content,
        token_usage=TokenUsage(
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=input_tokens + output_tokens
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
def core_client(client, provider):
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

    def create_executor():
        return GraphExecutor(
            provider=provider,
            registry=registry
        )

    service = InferenceService(
        executor_factory=create_executor
    )

    client.app.dependency_overrides[
        get_inference_service
    ] = lambda: service

    try:
        yield client

    finally:
        client.app.dependency_overrides.pop(
            get_inference_service,
            None
        )


def test_factual_inference(core_client, provider):
    response = core_client.post(
        "/api/inference",
        json={
            "prompt": "What is AI?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["status"] == "SUCCESS"
    assert data["route"] == "FAST"
    assert data["selected_model"] == "test-fast"
    assert data["answer"]

    provider.generate.assert_called_once()


def test_complex_inference(core_client):
    response = core_client.post(
        "/api/inference",
        json={
            "prompt": (
                "Design and optimize a "
                "distributed architecture."
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["route"] == "STRONG"
    assert data["selected_model"] == "test-strong"
    assert data["complexity"] == "COMPLEX"


def test_execution_graph_serialization(core_client):
    response = core_client.post(
        "/api/inference",
        json={
            "prompt": "What is AI?"
        }
    )

    assert response.status_code == 200

    data = response.json()
    graph = data["graph"]

    assert graph["graph_id"]
    assert graph["nodes"]
    assert graph["edges"]

    statuses = {
        node["node_id"]: node["status"]
        for node in graph["nodes"]
    }

    assert statuses["start"] == "SUCCESS"
    assert statuses["primary_inference"] == "SUCCESS"
    assert statuses["verification"] == "SUCCESS"
    assert statuses["escalation"] == "SKIPPED"
    assert statuses["end"] == "SUCCESS"


def test_resource_metrics_serialization(core_client):
    response = core_client.post(
        "/api/inference",
        json={
            "prompt": "What is AI?"
        }
    )

    assert response.status_code == 200

    metrics = response.json()["metrics"]

    assert metrics["total_attempts"] == 1
    assert metrics["latency_ms"] >= 0
    assert metrics["estimated_cost_usd"] > 0
    assert metrics["accounted_cost_usd"] > 0

    assert metrics["token_usage"]["total_tokens"] == 200
    assert metrics["remaining_budget_usd"] > 0

    assert metrics["budget_exceeded"] is False
    assert metrics["deadline_exceeded"] is False


def test_zero_budget_rejected(
    core_client,
    provider
):
    response = core_client.post(
        "/api/inference",
        json={
            "prompt": "What is AI?",
            "constraints": {
                "max_cost_usd": 0
            }
        }
    )

    assert response.status_code == 422

    data = response.json()

    assert data["success"] is False
    assert data["error"]["code"] == "BUDGET_EXCEEDED"

    provider.generate.assert_not_called()


def test_unsupported_image_request(
    core_client,
    provider
):
    response = core_client.post(
        "/api/inference",
        json={
            "prompt": "Describe this image.",
            "modality": "IMAGE"
        }
    )

    assert response.status_code == 400
    assert response.json()["success"] is False

    provider.generate.assert_not_called()


def test_document_retrieval_failure(
    core_client,
    provider
):
    response = core_client.post(
        "/api/inference",
        json={
            "prompt": "Summarize this report.",
            "document_ids": [
                "demo-document"
            ]
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is False
    assert data["status"] == "FAILED"
    assert data["route"] == "HYBRID_RAG"
    assert data["answer"] is None

    assert "vector_retrieval" in data["failed_nodes"]
    assert "keyword_retrieval" in data["failed_nodes"]

    provider.generate.assert_not_called()


def test_conditional_escalation(
    core_client,
    provider
):
    provider.generate.side_effect = [
        make_response(
            model_id="test-fast",
            content="Incomplete response",
            finish_reason="length"
        ),
        make_response(
            model_id="test-strong",
            content="Improved complete response"
        )
    ]

    response = core_client.post(
        "/api/inference",
        json={
            "prompt": "Explain machine learning."
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is True
    assert data["selected_model"] == "test-strong"
    assert data["answer"] == "Improved complete response"

    assert data["metrics"]["escalation_count"] == 1
    assert data["metrics"]["total_attempts"] == 2

    assert provider.generate.call_count == 2


def test_failed_verification_with_escalation_disabled(
    core_client,
    provider
):
    provider.generate.side_effect = None

    provider.generate.return_value = make_response(
        finish_reason="length"
    )

    response = core_client.post(
        "/api/inference",
        json={
            "prompt": "What is AI?",
            "constraints": {
                "allow_escalation": False
            }
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is False
    assert data["status"] == "FAILED"
    assert data["answer"] is None
    assert data["verification"]["passed"] is False
    assert data["metrics"]["escalation_count"] == 0

    provider.generate.assert_called_once()


def test_provider_failure_preserves_trace(
    core_client,
    provider
):
    provider.generate.side_effect = ProviderError(
        "Groq authentication failed"
    )

    response = core_client.post(
        "/api/inference",
        json={
            "prompt": "What is AI?",
            "constraints": {
                "allow_escalation": False
            }
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is False
    assert data["status"] == "FAILED"

    assert "primary_inference" in data["failed_nodes"]

    assert data["metrics"]["total_attempts"] == 1
    assert data["metrics"]["cost_uncertain"] is True

    provider.generate.assert_called_once()


def test_execution_isolation(core_client):
    payload = {
        "prompt": "What is AI?"
    }

    first = core_client.post(
        "/api/inference",
        json=payload
    )

    second = core_client.post(
        "/api/inference",
        json=payload
    )

    assert first.status_code == 200
    assert second.status_code == 200

    first_data = first.json()
    second_data = second.json()

    assert (
        first_data["execution_id"]
        != second_data["execution_id"]
    )

    assert first_data["metrics"]["total_attempts"] == 1
    assert second_data["metrics"]["total_attempts"] == 1


def test_runtime_budget_overrun(
    core_client,
    provider
):
    provider.generate.side_effect = None

    provider.generate.return_value = make_response(
        input_tokens=1_000_000,
        output_tokens=100
    )

    response = core_client.post(
        "/api/inference",
        json={
            "prompt": "What is AI?"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["success"] is False
    assert data["status"] == "BUDGET_EXCEEDED"
    assert data["answer"] is None

    assert data["metrics"]["budget_exceeded"] is True
    assert data["metrics"]["remaining_budget_usd"] == 0

    provider.generate.assert_called_once()