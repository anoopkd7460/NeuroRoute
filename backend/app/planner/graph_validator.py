import networkx as nx

from app.api.schemas.graph import (
    EdgeCondition,
    ExecutionGraph,
    GraphValidationResult,
    NodeType
)


class GraphValidator:

    @staticmethod
    def to_networkx(
        plan: ExecutionGraph
    ) -> nx.DiGraph:

        graph = nx.DiGraph()

        for node in plan.nodes:
            graph.add_node(
                node.node_id,
                **node.model_dump(mode="json")
            )

        for edge in plan.edges:
            graph.add_edge(
                edge.source,
                edge.target,
                condition=edge.condition.value
            )

        return graph

    def validate(
        self,
        plan: ExecutionGraph
    ) -> GraphValidationResult:

        errors = []

        node_ids = [
            node.node_id
            for node in plan.nodes
        ]

        node_map = {
            node.node_id: node
            for node in plan.nodes
        }

        if not node_ids:
            errors.append("Graph has no nodes")

        if len(node_ids) != len(set(node_ids)):
            errors.append("Duplicate node IDs detected")

        if plan.entry_node not in node_map:
            errors.append("Entry node is missing")

        if plan.terminal_node not in node_map:
            errors.append("Terminal node is missing")

        if plan.entry_node == plan.terminal_node:
            errors.append(
                "Entry and terminal nodes must differ"
            )

        start_nodes = [
            node for node in plan.nodes
            if node.node_type == NodeType.START
        ]

        terminal_nodes = [
            node for node in plan.nodes
            if node.node_type == NodeType.TERMINATION
        ]

        if (
            len(start_nodes) != 1
            or start_nodes[0].node_id
            != plan.entry_node
        ):
            errors.append(
                "Graph must contain exactly one START node"
            )

        if (
            len(terminal_nodes) != 1
            or terminal_nodes[0].node_id
            != plan.terminal_node
        ):
            errors.append(
                "Graph must contain exactly one "
                "TERMINATION node"
            )

        edge_pairs = set()

        for edge in plan.edges:

            if (
                edge.source not in node_map
                or edge.target not in node_map
            ):
                errors.append(
                    f"Invalid edge: "
                    f"{edge.source} -> {edge.target}"
                )

                continue

            pair = (
                edge.source,
                edge.target
            )

            if pair in edge_pairs:
                errors.append(
                    f"Duplicate edge: {pair}"
                )

            edge_pairs.add(pair)

            if (
                edge.condition != EdgeCondition.ALWAYS
                and node_map[edge.source].node_type
                != NodeType.VERIFICATION
            ):
                errors.append(
                    "Conditional edge must originate "
                    "from a verification node"
                )

        if errors:
            return GraphValidationResult(
                valid=False,
                errors=errors
            )

        graph = self.to_networkx(plan)

        if not nx.is_directed_acyclic_graph(graph):

            errors.append(
                "Cycle detected in execution graph"
            )

            return GraphValidationResult(
                valid=False,
                errors=errors
            )

        if graph.in_degree(plan.entry_node) != 0:
            errors.append(
                "Entry node cannot have incoming edges"
            )

        if graph.out_degree(plan.terminal_node) != 0:
            errors.append(
                "Terminal node cannot have outgoing edges"
            )

        reachable = (
            nx.descendants(
                graph,
                plan.entry_node
            )
            | {plan.entry_node}
        )

        can_terminate = (
            nx.ancestors(
                graph,
                plan.terminal_node
            )
            | {plan.terminal_node}
        )

        for node in plan.nodes:

            if node.node_id not in reachable:

                errors.append(
                    f"Unreachable node: {node.node_id}"
                )

            if node.node_id not in can_terminate:

                errors.append(
                    f"Node cannot reach terminal: "
                    f"{node.node_id}"
                )

            incoming = set(
                graph.predecessors(node.node_id)
            )

            if (
                incoming != set(node.dependencies)
                or len(node.dependencies)
                != len(set(node.dependencies))
            ):

                errors.append(
                    f"Dependency mismatch: "
                    f"{node.node_id}"
                )

            if (
                node.node_type in {
                    NodeType.MODEL_INFERENCE,
                    NodeType.VISION_INFERENCE,
                    NodeType.AUDIO_TRANSCRIPTION,
                    NodeType.ESCALATION
                }
                and not node.model_id
            ):

                errors.append(
                    f"Missing model ID: "
                    f"{node.node_id}"
                )

            outgoing = [
                edge for edge in plan.edges
                if edge.source == node.node_id
            ]

            conditional = [
                edge for edge in outgoing
                if edge.condition
                != EdgeCondition.ALWAYS
            ]

            if conditional:
                conditions = [
                    edge.condition
                    for edge in outgoing
                ]

                if (
                    len(conditions) != 2
                    or set(conditions) != {
                        EdgeCondition.PASSED,
                        EdgeCondition.FAILED
                    }
                ):
                    errors.append(
                        f"Incomplete conditional branches: "
                        f"{node.node_id}"
                    )

        return GraphValidationResult(
            valid=not errors,
            errors=errors,
            topological_order=(
                list(nx.topological_sort(graph))
                if not errors
                else []
            )
        )