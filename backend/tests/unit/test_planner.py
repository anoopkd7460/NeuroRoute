import networkx as nx

import pytest

from app.api.schemas.graph import (
    EdgeCondition,
    NodeType
)

from app.api.schemas.inference import (
    ExecutionConstraints,
    InferenceRequest
)

from app.core.config import Settings

from app.models.registry import build_registry

from app.planner.graph_planner import (
    GraphPlanner,
    get_graph_planner
)

from app.planner.graph_validator import (
    GraphValidator
)

from app.planner.routing_policy import (
    RoutingPolicy
)


@pytest.fixture
def planner():

    registry = build_registry(
        Settings(
            _env_file=None,
            FAST_MODEL_ID="test-fast",
            STRONG_MODEL_ID="test-strong"
        )
    )

    return GraphPlanner(
        routing_policy=RoutingPolicy(registry)
    )


def test_simple_graph(planner):

    graph = planner.plan(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    assert graph.route == "FAST"

    assert graph.selected_model == "test-fast"


def test_complex_graph(planner):

    graph = planner.plan(
        InferenceRequest(
            prompt=(
                "Design and optimize a "
                "distributed system architecture."
            )
        )
    )

    assert graph.route == "STRONG"

    assert graph.selected_model == "test-strong"


def test_rag_graph(planner):

    graph = planner.plan(
        InferenceRequest(
            prompt="Summarize this report.",
            document_ids=["doc-1"]
        )
    )

    types = {
        node.node_type
        for node in graph.nodes
    }

    assert graph.route == "HYBRID_RAG"

    assert NodeType.VECTOR_RETRIEVAL in types

    assert NodeType.KEYWORD_RETRIEVAL in types

    assert NodeType.RETRIEVAL_FUSION in types


def test_rag_fusion_dependencies(planner):

    graph = planner.plan(
        InferenceRequest(
            prompt="Summarize this report.",
            document_ids=["doc-1"]
        )
    )

    fusion = next(
        node for node in graph.nodes
        if node.node_id == "retrieval_fusion"
    )

    assert set(fusion.dependencies) == {
        "vector_retrieval",
        "keyword_retrieval"
    }

    assert fusion.configuration["join_mode"] == "ALL"


def test_escalation_node(planner):

    graph = planner.plan(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    assert graph.escalation_model == "test-strong"

    assert any(
        node.node_type == NodeType.ESCALATION
        for node in graph.nodes
    )


def test_conditional_escalation_edge(planner):

    graph = planner.plan(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    assert any(
        edge.source == "verification"
        and edge.target == "escalation"
        and edge.condition == EdgeCondition.FAILED
        for edge in graph.edges
    )


def test_no_escalation_for_strong_model(planner):

    graph = planner.plan(
        InferenceRequest(
            prompt="Optimize a distributed architecture."
        )
    )

    assert graph.escalation_model is None


def test_disabled_escalation_graph(planner):

    graph = planner.plan(
        InferenceRequest(
            prompt="What is AI?",
            constraints=ExecutionConstraints(
                allow_escalation=False
            )
        )
    )

    assert graph.escalation_model is None

    assert len(graph.nodes) == 4


def test_graph_is_dag(planner):

    graph = planner.plan(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    nx_graph = GraphValidator.to_networkx(
        graph
    )

    assert nx.is_directed_acyclic_graph(
        nx_graph
    )


def test_graph_validation(planner):

    graph = planner.plan(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    result = GraphValidator().validate(
        graph
    )

    assert result.valid


def test_graph_serialization(planner):

    graph = planner.plan(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    data = graph.model_dump(mode="json")

    assert "nodes" in data

    assert "edges" in data

    assert data["route"] == "FAST"


def test_different_request_graphs(planner):

    simple = planner.plan(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    document = planner.plan(
        InferenceRequest(
            prompt="Summarize this report.",
            document_ids=["doc-1"]
        )
    )

    assert len(document.nodes) > len(
        simple.nodes
    )

    assert simple.route != document.route


def test_planning_latency(planner):

    graph = planner.plan(
        InferenceRequest(
            prompt="What is AI?"
        )
    )

    assert graph.planning_latency_ms >= 0


def test_graph_unique_id(planner):

    request = InferenceRequest(
        prompt="What is AI?"
    )

    first = planner.plan(request)

    second = planner.plan(request)

    assert first.graph_id != second.graph_id


def test_evidence_verification_mode(planner):

    graph = planner.plan(
        InferenceRequest(
            prompt="Summarize this report.",
            document_ids=["doc-1"]
        )
    )

    assert (
        graph.metadata["verification_mode"]
        == "EVIDENCE"
    )


def test_max_path_budget(planner):

    request = InferenceRequest(
        prompt="What is AI?"
    )

    graph = planner.plan(request)

    assert (
        graph.estimated_max_path_cost
        <= request.constraints.max_cost_usd
    )


def test_planner_cache():

    assert (
        get_graph_planner()
        is get_graph_planner()
    )