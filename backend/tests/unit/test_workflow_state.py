from time import perf_counter

from app.api.schemas.graph import (
    NodeStatus
)

from app.api.schemas.inference import (
    InferenceRequest
)

from app.core.config import Settings

from app.intelligence.request_analyzer import (
    RequestAnalyzer
)

from app.models.registry import (
    build_registry
)

from app.planner.graph_planner import (
    GraphPlanner
)

from app.planner.routing_policy import (
    RoutingPolicy
)

from app.workflow.state import (
    NodeResult,
    create_initial_state,
    merge_results
)


def make_state():

    request = InferenceRequest(
        prompt="What is AI?"
    )

    analysis = RequestAnalyzer().analyze(
        request
    )

    registry = build_registry(
        Settings(
            _env_file=None,
            FAST_MODEL_ID="test-fast",
            STRONG_MODEL_ID="test-strong"
        )
    )

    planner = GraphPlanner(
        RoutingPolicy(registry)
    )

    plan = planner.plan(
        request,
        analysis
    )

    return create_initial_state(
        request,
        analysis,
        plan,
        perf_counter()
    )


def test_initial_state():

    state = make_state()

    assert state["execution_id"]

    assert state["results"] == {}

    assert state["request"].prompt == (
        "What is AI?"
    )


def test_unique_execution_id():

    first = make_state()

    second = make_state()

    assert (
        first["execution_id"]
        != second["execution_id"]
    )


def test_parallel_result_merge():

    first = {
        "vector": NodeResult(
            node_id="vector",
            status=NodeStatus.SUCCESS
        )
    }

    second = {
        "keyword": NodeResult(
            node_id="keyword",
            status=NodeStatus.SUCCESS
        )
    }

    merged = merge_results(
        first,
        second
    )

    assert len(merged) == 2

    assert "vector" in merged

    assert "keyword" in merged

    assert len(first) == 1


def test_node_result_serialization():

    result = NodeResult(
        node_id="model",
        status=NodeStatus.SUCCESS,
        content="Test answer"
    )

    data = result.model_dump(
        mode="json"
    )

    assert data["status"] == "SUCCESS"

    assert data["content"] == "Test answer"