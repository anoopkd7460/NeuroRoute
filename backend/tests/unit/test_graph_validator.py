import pytest

from app.api.schemas.graph import (
    EdgeCondition,
    ExecutionGraph,
    GraphEdge,
    GraphNode,
    NodeType
)

from app.planner.graph_validator import (
    GraphValidator
)

from app.planner.node_registry import (
    NodeRegistry
)


@pytest.fixture
def validator():

    return GraphValidator()


@pytest.fixture
def graph():

    return ExecutionGraph(
        route="FAST",
        routing_reason="Test routing",
        selected_model="test-fast",
        nodes=[
            GraphNode(
                node_id="start",
                node_type=NodeType.START,
                display_name="Start"
            ),
            GraphNode(
                node_id="model",
                node_type=NodeType.MODEL_INFERENCE,
                display_name="Model",
                model_id="test-fast",
                dependencies=["start"]
            ),
            GraphNode(
                node_id="end",
                node_type=NodeType.TERMINATION,
                display_name="End",
                dependencies=["model"]
            )
        ],
        edges=[
            GraphEdge(
                source="start",
                target="model"
            ),
            GraphEdge(
                source="model",
                target="end"
            )
        ]
    )


def test_valid_graph(validator, graph):

    result = validator.validate(graph)

    assert result.valid


def test_topological_order(validator, graph):

    result = validator.validate(graph)

    assert result.topological_order == [
        "start",
        "model",
        "end"
    ]


def test_cycle_detection(validator, graph):

    graph.edges.append(
        GraphEdge(
            source="end",
            target="start"
        )
    )

    result = validator.validate(graph)

    assert not result.valid

    assert any(
        "Cycle" in error
        for error in result.errors
    )


def test_duplicate_nodes(validator, graph):

    graph.nodes.append(
        graph.nodes[0].model_copy()
    )

    assert not validator.validate(graph).valid


def test_invalid_edge(validator, graph):

    graph.edges.append(
        GraphEdge(
            source="unknown",
            target="end"
        )
    )

    assert not validator.validate(graph).valid


def test_missing_entry(validator, graph):

    graph.entry_node = "unknown"

    assert not validator.validate(graph).valid


def test_missing_terminal(validator, graph):

    graph.terminal_node = "unknown"

    assert not validator.validate(graph).valid


def test_unreachable_node(validator, graph):

    graph.nodes.append(
        GraphNode(
            node_id="orphan",
            node_type=NodeType.VERIFICATION,
            display_name="Orphan"
        )
    )

    result = validator.validate(graph)

    assert not result.valid

    assert any(
        "Unreachable" in error
        for error in result.errors
    )


def test_dependency_mismatch(validator, graph):

    graph.nodes[1].dependencies = []

    assert not validator.validate(graph).valid


def test_invalid_conditional_edge(
    validator,
    graph
):

    graph.edges[0].condition = (
        EdgeCondition.FAILED
    )

    assert not validator.validate(graph).valid


def test_duplicate_edges(validator, graph):

    graph.edges.append(
        graph.edges[0].model_copy()
    )

    assert not validator.validate(graph).valid


def test_missing_model_id(validator, graph):

    graph.nodes[1].model_id = None

    assert not validator.validate(graph).valid


def test_node_registry_requires_model():

    registry = NodeRegistry()

    with pytest.raises(ValueError):

        registry.create_node(
            "model",
            NodeType.MODEL_INFERENCE
        )


def test_node_registry_types():

    registry = NodeRegistry()

    assert len(registry.list_types()) == 11