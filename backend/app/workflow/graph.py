from app.verification.semantic_verifier import SemanticVerifier

from app.workflow.nodes.multimodal_node import MultimodalNode

from time import perf_counter

from langgraph.graph import (
    StateGraph,
    START,
    END
)

from app.api.schemas.graph import (
    EdgeCondition,
    ExecutionGraph,
    GraphNode,
    NodeStatus,
    NodeType
)

from app.core.exceptions import (
    NeuroRouteError
)

from app.models.base_provider import (
    BaseProvider
)

from app.models.registry import (
    ModelRegistry
)

from app.planner.graph_validator import (
    GraphValidator
)

from app.workflow.nodes.model_node import (
    ModelNode
)

from app.workflow.nodes.retrieval_node import (
    RetrievalNode
)

from app.workflow.nodes.verification_node import (
    VerificationNode
)

from app.workflow.nodes.escalation_node import (
    EscalationNode
)

from app.workflow.state import (
    NodeResult,
    WorkflowState
)


class GraphCompiler:

    def __init__(
        self,
        provider: BaseProvider,
        registry: ModelRegistry
    ):

        self.validator = GraphValidator()

        self.model_node = ModelNode(
            provider,
            registry
        )

        self.multimodal_node = MultimodalNode(registry)

        self.retrieval_node = RetrievalNode()

        self.verification_node = VerificationNode(
            semantic_verifier=SemanticVerifier(
                provider,
                registry
            )
        )

        self.escalation_node = EscalationNode(
            self.model_node
        )

    def execute_node(
        self,
        state: WorkflowState,
        node: GraphNode
    ) -> NodeResult:

        if node.node_type == NodeType.START:

            return NodeResult(
                node_id=node.node_id,
                status=NodeStatus.SUCCESS
            )

        if node.node_type == NodeType.TERMINATION:

            final_verification = (
                state["results"].get(
                    "final_verification"
                )
                or state["results"].get(
                    "verification"
                )
            )

            passed = (
                final_verification is not None
                and final_verification.verification
                is not None
                and final_verification.verification.passed
            )

            return NodeResult(
                node_id=node.node_id,
                status=(
                    NodeStatus.SUCCESS
                    if passed
                    else NodeStatus.FAILED
                ),
                error=(
                    None
                    if passed
                    else "Workflow verification did not pass"
                )
            )

        dependency_results = [
            state["results"].get(dependency)
            for dependency in node.dependencies
        ]

        dependency_failed = any(
            result is None
            or result.status != NodeStatus.SUCCESS
            for result in dependency_results
        )

        if dependency_failed:

            can_verify_failure = (
                node.node_type == NodeType.VERIFICATION
                and len(dependency_results) == 1
                and dependency_results[0] is not None
                and dependency_results[0].status
                == NodeStatus.FAILED
            )

            if not can_verify_failure:

                return NodeResult(
                    node_id=node.node_id,
                    status=NodeStatus.SKIPPED,
                    error="Required dependency did not succeed"
                )

        if node.node_type in {
            NodeType.MEDIA_VALIDATION,
            NodeType.VISION_INFERENCE,
            NodeType.AUDIO_TRANSCRIPTION
        }:
            return self.multimodal_node.execute(
                state,
                node
            )

        if node.node_type == NodeType.MODEL_INFERENCE:

            return self.model_node.execute(
                state,
                node
            )

        if node.node_type in {

            NodeType.VECTOR_RETRIEVAL,
            NodeType.KEYWORD_RETRIEVAL,
            NodeType.RETRIEVAL_FUSION

        }:

            return self.retrieval_node.execute(
                state,
                node
            )

        if node.node_type == NodeType.VERIFICATION:

            return self.verification_node.execute(
                state,
                node
            )

        if node.node_type == NodeType.ESCALATION:

            return self.escalation_node.execute(
                state,
                node
            )

        return NodeResult(
            node_id=node.node_id,
            status=NodeStatus.FAILED,
            error=(
                f"Unsupported node type: "
                f"{node.node_type.value}"
            )
        )

    def make_node(
        self,
        node: GraphNode
    ):

        def run(
            state: WorkflowState
        ) -> dict:

            started_at = perf_counter()

            try:

                result = self.execute_node(
                    state,
                    node
                )

            except NeuroRouteError as exc:

                result = NodeResult(
                    node_id=node.node_id,
                    status=NodeStatus.FAILED,
                    error=exc.message
                )

            except Exception as exc:

                result = NodeResult(
                    node_id=node.node_id,
                    status=NodeStatus.FAILED,
                    error=(
                        f"Unexpected node error: "
                        f"{type(exc).__name__}"
                    )
                )

            result.latency_ms = (
                perf_counter() - started_at
            ) * 1000

            return {
                "results": {
                    node.node_id: result
                }
            }

        return run

    @staticmethod
    def make_condition(
        node_id: str
    ):

        def choose(
            state: WorkflowState
        ) -> str:

            result = state["results"].get(
                node_id
            )

            if (
                result is not None
                and result.verification is not None
                and result.verification.passed
            ):

                return EdgeCondition.PASSED.value

            return EdgeCondition.FAILED.value

        return choose

    def compile(
        self,
        plan: ExecutionGraph
    ):

        validation = self.validator.validate(
            plan
        )

        if not validation.valid:

            raise NeuroRouteError(
                message="; ".join(
                    validation.errors
                ),
                code="INVALID_EXECUTION_GRAPH",
                status_code=500
            )

        builder = StateGraph(
            WorkflowState
        )

        for node in plan.nodes:

            builder.add_node(
                node.node_id,
                self.make_node(node)
            )

        builder.add_edge(
            START,
            plan.entry_node
        )

        joined_edges = set()

        for node in plan.nodes:

            if (
                node.configuration.get("join_mode")
                == "ALL"
                and len(node.dependencies) > 1
            ):

                builder.add_edge(
                    node.dependencies,
                    node.node_id
                )

                joined_edges.update(
                    (
                        dependency,
                        node.node_id
                    )
                    for dependency
                    in node.dependencies
                )

        for edge in plan.edges:

            if (
                edge.condition
                != EdgeCondition.ALWAYS
            ):

                continue

            if (
                edge.source,
                edge.target
            ) in joined_edges:

                continue

            builder.add_edge(
                edge.source,
                edge.target
            )

        for node in plan.nodes:

            conditional_edges = [

                edge

                for edge in plan.edges

                if (
                    edge.source == node.node_id
                    and edge.condition
                    != EdgeCondition.ALWAYS
                )
            ]

            if conditional_edges:

                destinations = {
                    edge.condition.value: edge.target
                    for edge in conditional_edges
                }

                builder.add_conditional_edges(
                    node.node_id,
                    self.make_condition(
                        node.node_id
                    ),
                    destinations
                )

        builder.add_edge(
            plan.terminal_node,
            END
        )

        return builder.compile()