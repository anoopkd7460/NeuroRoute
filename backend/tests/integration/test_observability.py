import json

from unittest.mock import MagicMock
from uuid import uuid4

import pytest

from app.api.schemas.graph import NodeStatus

from app.api.schemas.inference import (
    ExecutionStatus,
    ExecutionMetrics,
    TokenUsage,
    VerificationResult
)

from app.observability.trace_service import TraceService

from app.services.inference_service import (
    InferenceService,
    get_inference_service
)

from app.storage.trace_store import (
    TraceStore,
    get_trace_store
)

from app.workflow.state import (
    NodeResult,
    WorkflowResult
)


@pytest.fixture
def store(tmp_path):

    database = tmp_path / "traces.db"

    instance = TraceStore(
        f"sqlite:///{database.as_posix()}"
    )

    yield instance

    instance.close()


@pytest.fixture
def workflow_result():

    verification = VerificationResult(
        passed=True,
        confidence_score=0.9,
        reasons=["Structural verification passed"],
        escalation_required=False
    )

    return WorkflowResult(

        execution_id=str(uuid4()),

        success=True,

        status=ExecutionStatus.SUCCESS,

        answer="PRIVATE_ANSWER",

        route="FAST",

        routing_reason="Selected FAST model",

        selected_model="test-fast",

        verification=verification,

        metrics=ExecutionMetrics(

            latency_ms=500,

            estimated_cost_usd=0.0001,

            accounted_cost_usd=0.0001,

            token_usage=TokenUsage(
                input_tokens=100,
                output_tokens=50,
                total_tokens=150
            ),

            total_attempts=1
        ),

        graph={
            "graph_id": str(uuid4()),

            "nodes": [
                {
                    "node_id": "primary_inference",
                    "node_type": "MODEL_INFERENCE",
                    "status": "SUCCESS",
                    "configuration": {
                        "prompt": "PRIVATE_PROMPT"
                    }
                }
            ],

            "edges": [],

            "metadata": {
                "task_category": "FACTUAL",
                "media": {
                    "filename": "PRIVATE_FILENAME"
                }
            }
        },

        node_results={
            "primary_inference": NodeResult(
                node_id="primary_inference",
                status=NodeStatus.SUCCESS,
                model_id="test-fast",
                content="PRIVATE_NODE_CONTENT",
                latency_ms=450
            ),

            "verification": NodeResult(
                node_id="verification",
                status=NodeStatus.SUCCESS,
                verification=verification
            )
        },

        completed_nodes=[
            "primary_inference",
            "verification"
        ],

        sources=[
            {
                "text": "PRIVATE_DOCUMENT_CONTENT"
            }
        ]
    )


@pytest.fixture
def trace_client(
    client,
    store,
    workflow_result
):

    executor = MagicMock()

    executor.execute.return_value = workflow_result

    service = InferenceService(
        executor_factory=lambda: executor,
        trace_store=store
    )

    client.app.dependency_overrides[
        get_trace_store
    ] = lambda: store

    client.app.dependency_overrides[
        get_inference_service
    ] = lambda: service

    try:

        yield client

    finally:

        client.app.dependency_overrides.pop(
            get_trace_store,
            None
        )

        client.app.dependency_overrides.pop(
            get_inference_service,
            None
        )


def test_automatic_trace_recording(
    trace_client,
    workflow_result
):

    response = trace_client.post(
        "/api/inference",

        json={
            "prompt": "What is AI?"
        }
    )

    assert response.status_code == 200

    execution_id = response.json()[
        "execution_id"
    ]

    trace = trace_client.get(
        f"/api/executions/{execution_id}"
    )

    assert trace.status_code == 200

    assert trace.json()["execution_id"] == (
        workflow_result.execution_id
    )


def test_execution_history(
    trace_client,
    store,
    workflow_result
):

    TraceService(store).record(
        workflow_result
    )

    response = trace_client.get(
        "/api/executions"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["count"] == 1

    assert data["executions"][0][
        "selected_model"
    ] == "test-fast"


def test_execution_trace_not_found(
    trace_client
):

    response = trace_client.get(
        f"/api/executions/{uuid4()}"
    )

    assert response.status_code == 404


def test_dashboard_metrics(
    trace_client,
    store,
    workflow_result
):

    TraceService(store).record(
        workflow_result
    )

    response = trace_client.get(
        "/api/metrics/summary"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_executions"] == 1

    assert data["successful_executions"] == 1

    assert data["success_rate"] == 1.0

    assert data["average_latency_ms"] == 500

    assert data["total_estimated_cost_usd"] == (
        pytest.approx(0.0001)
    )

    assert data["total_known_tokens"] == 150


def test_trace_excludes_private_content(
    store,
    workflow_result
):

    service = TraceService(store)

    service.record(workflow_result)

    trace = store.get_execution(
        workflow_result.execution_id
    )

    serialized = json.dumps(trace)

    assert "PRIVATE_ANSWER" not in serialized

    assert "PRIVATE_PROMPT" not in serialized

    assert "PRIVATE_FILENAME" not in serialized

    assert "PRIVATE_NODE_CONTENT" not in serialized

    assert "PRIVATE_DOCUMENT_CONTENT" not in serialized

    assert trace["source_count"] == 1

    assert trace["node_results"]


def test_duplicate_execution_not_counted(
    store,
    workflow_result
):

    service = TraceService(store)

    service.record(workflow_result)

    service.record(workflow_result)

    assert store.summary()[
        "total_executions"
    ] == 1


def test_failed_execution_and_unknown_usage(
    store,
    workflow_result
):

    failed = workflow_result.model_copy(
        update={

            "execution_id": str(uuid4()),

            "success": False,

            "status": ExecutionStatus.FAILED,

            "answer": None,

            "metrics": ExecutionMetrics(
                latency_ms=100,
                estimated_cost_usd=None,
                token_usage=None,
                cost_uncertain=True
            )
        }
    )

    service = TraceService(store)

    service.record(workflow_result)

    service.record(failed)

    summary = store.summary()

    assert summary["total_executions"] == 2

    assert summary["failed_executions"] == 1

    assert summary["success_rate"] == 0.5

    assert summary["unknown_cost_executions"] == 1

    assert summary["unknown_token_executions"] == 1


def test_history_limit(
    trace_client,
    store,
    workflow_result
):

    service = TraceService(store)

    for _ in range(3):

        service.record(
            workflow_result.model_copy(
                update={
                    "execution_id": str(uuid4())
                }
            )
        )

    response = trace_client.get(
        "/api/executions?limit=2"
    )

    assert response.status_code == 200

    assert response.json()["count"] == 2

    invalid = trace_client.get(
        "/api/executions?limit=101"
    )

    assert invalid.status_code == 422