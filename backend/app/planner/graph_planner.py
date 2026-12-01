from app.api.schemas.multimodal import MultimodalInferenceRequest
from app.api.schemas.inference import Modality
from app.core.exceptions import InvalidRequestError
from app.planner.multimodal_planner import MultimodalPlanner

from functools import lru_cache
from time import perf_counter

from app.api.schemas.graph import (
    EdgeCondition,
    ExecutionGraph,
    GraphEdge,
    GraphNode,
    NodeType
)

from app.api.schemas.inference import (
    InferenceRequest
)

from app.core.config import get_settings

from app.core.exceptions import (
    NeuroRouteError
)

from app.intelligence.request_analyzer import (
    RequestAnalysis,
    get_request_analyzer
)

from app.planner.graph_validator import (
    GraphValidator
)

from app.planner.node_registry import (
    NodeRegistry
)

from app.planner.routing_policy import (
    RoutingPolicy
)


class GraphPlanner:

    def __init__(
        self,
        routing_policy: RoutingPolicy | None = None
    ):

        self.settings = get_settings()

        self.node_registry = NodeRegistry()

        self.validator = GraphValidator()

        self.routing_policy = (
            routing_policy
            if routing_policy is not None
            else RoutingPolicy()
        )

        self.analyzer = get_request_analyzer()

    def plan(
        self,
        request: InferenceRequest,
        analysis: RequestAnalysis | None = None
    ) -> ExecutionGraph:

        started_at = perf_counter()

        if analysis is None:
            analysis = self.analyzer.analyze(
                request
            )

        if request.modality in {Modality.IMAGE, Modality.AUDIO}:

            if not isinstance(request, MultimodalInferenceRequest):
                raise InvalidRequestError(
                    "Validated media must be supplied through "
                    "the multimodal inference endpoint"
                )

            return MultimodalPlanner(
                self.routing_policy
            ).plan(request, analysis)

        decision = self.routing_policy.select(
            analysis
        )

        nodes: list[GraphNode] = []

        edges: list[GraphEdge] = []

        def add_node(
            node_id,
            node_type,
            **kwargs
        ):

            node = self.node_registry.create_node(
                node_id=node_id,
                node_type=node_type,
                **kwargs
            )

            nodes.append(node)

            return node

        def connect(
            source,
            target,
            condition=EdgeCondition.ALWAYS
        ):

            edges.append(
                GraphEdge(
                    source=source,
                    target=target,
                    condition=condition
                )
            )

        add_node(
            "start",
            NodeType.START
        )

        previous_node = "start"

        if analysis.retrieval_required:

            add_node(
                "vector_retrieval",
                NodeType.VECTOR_RETRIEVAL,
                dependencies=["start"],
                configuration={
                    "top_k": (
                        self.settings.VECTOR_TOP_K
                    ),
                    "document_ids": (
                        request.document_ids
                    )
                }
            )

            add_node(
                "keyword_retrieval",
                NodeType.KEYWORD_RETRIEVAL,
                dependencies=["start"],
                configuration={
                    "top_k": (
                        self.settings.BM25_TOP_K
                    ),
                    "document_ids": (
                        request.document_ids
                    )
                }
            )

            add_node(
                "retrieval_fusion",
                NodeType.RETRIEVAL_FUSION,
                dependencies=[
                    "vector_retrieval",
                    "keyword_retrieval"
                ],
                configuration={
                    "algorithm": "RRF",
                    "top_k": (
                        self.settings.HYBRID_TOP_K
                    ),
                    "rrf_k": self.settings.RRF_K,
                    "join_mode": "ALL"
                }
            )

            connect(
                "start",
                "vector_retrieval"
            )

            connect(
                "start",
                "keyword_retrieval"
            )

            connect(
                "vector_retrieval",
                "retrieval_fusion"
            )

            connect(
                "keyword_retrieval",
                "retrieval_fusion"
            )

            previous_node = "retrieval_fusion"

        selected_model = decision.selected_model

        add_node(
            "primary_inference",
            NodeType.MODEL_INFERENCE,

            model_id=selected_model.model_id,

            display_name=(
                f"{selected_model.model_tier.value} "
                f"Model Inference"
            ),

            dependencies=[previous_node],

            estimated_cost=(
                decision.estimated_cost
            ),

            configuration={
                "model_tier": (
                    selected_model.model_tier.value
                ),
                "modality": analysis.modality.value,
                "max_output_tokens": (
                    request.constraints
                    .max_output_tokens
                ),
                "estimated_input_tokens": (
                    decision.estimated_input_tokens
                ),
                "retrieval_required": (
                    analysis.retrieval_required
                )
            }
        )

        connect(
            previous_node,
            "primary_inference"
        )

        verification_mode = (
            "EVIDENCE"
            if analysis.retrieval_required
            else "ENHANCED"
            if analysis.enhanced_verification_required
            else "STANDARD"
        )

        add_node(
            "verification",
            NodeType.VERIFICATION,

            display_name=(
                f"{verification_mode} Verification"
            ),

            dependencies=[
                "primary_inference"
            ],

            configuration={
                "mode": verification_mode,
                "threshold": (
                    self.settings
                    .VERIFICATION_THRESHOLD
                )
            }
        )

        connect(
            "primary_inference",
            "verification"
        )

        if decision.escalation_model is not None:

            escalation = decision.escalation_model

            add_node(
                "escalation",
                NodeType.ESCALATION,

                model_id=escalation.model_id,

                display_name=(
                    "Strong Model Escalation"
                ),

                dependencies=[
                    "verification"
                ],

                estimated_cost=(
                    decision
                    .escalation_estimated_cost
                ),

                configuration={
                    "model_tier": (
                        escalation.model_tier.value
                    ),
                    "max_output_tokens": (
                        request.constraints
                        .max_output_tokens
                    ),
                    "estimated_input_tokens": (
                        decision
                        .estimated_escalation_input_tokens
                    ),
                    "max_escalations": 1
                }
            )

            add_node(
                "final_verification",
                NodeType.VERIFICATION,

                display_name=(
                    "Post-Escalation Verification"
                ),

                dependencies=[
                    "escalation"
                ],

                configuration={
                    "mode": verification_mode,
                    "threshold": (
                        self.settings
                        .VERIFICATION_THRESHOLD
                    )
                }
            )

            connect(
                "verification",
                "escalation",
                EdgeCondition.FAILED
            )

            connect(
                "escalation",
                "final_verification"
            )

            add_node(
                "end",
                NodeType.TERMINATION,

                dependencies=[
                    "verification",
                    "final_verification"
                ],

                configuration={
                    "join_mode": "ANY",
                    "require_verification": True
                }
            )

            connect(
                "verification",
                "end",
                EdgeCondition.PASSED
            )

            connect(
                "final_verification",
                "end"
            )

        else:

            add_node(
                "end",
                NodeType.TERMINATION,

                dependencies=[
                    "verification"
                ],

                configuration={
                    "join_mode": "ANY",
                    "require_verification": True
                }
            )

            connect(
                "verification",
                "end"
            )

        route = (
            "HYBRID_RAG"
            if analysis.retrieval_required
            else analysis.modality.value
            if analysis.modality.value
            in {"IMAGE", "AUDIO"}
            else selected_model.model_tier.value
        )

        graph = ExecutionGraph(
            nodes=nodes,

            edges=edges,

            route=route,

            routing_reason=decision.reason,

            selected_model=selected_model.model_id,

            escalation_model=(
                decision.escalation_model.model_id
                if decision.escalation_model
                else None
            ),

            estimated_cost=(
                decision.estimated_cost
            ),

            estimated_max_path_cost=(
                decision.estimated_cost
                + decision.escalation_estimated_cost
            ),

            metadata={
                "task_category": (
                    analysis.task_category.value
                ),
                "complexity": (
                    analysis.complexity.value
                ),
                "risk_level": (
                    analysis.risk_level.value
                ),
                "modality": (
                    analysis.modality.value
                ),
                "retrieval_required": (
                    analysis.retrieval_required
                ),
                "eligible_models": (
                    decision.eligible_models
                ),
                "verification_mode": (
                    verification_mode
                ),
                "max_cost_usd": (
                    request.constraints.max_cost_usd
                ),
                "max_latency_seconds": (
                    request.constraints
                    .max_latency_seconds
                )
            }
        )

        validation = self.validator.validate(
            graph
        )

        if not validation.valid:
            raise NeuroRouteError(
                message="; ".join(
                    validation.errors
                ),
                code="INVALID_EXECUTION_GRAPH",
                status_code=500
            )

        graph.metadata[
            "topological_order"
        ] = validation.topological_order

        graph.planning_latency_ms = (
            perf_counter() - started_at
        ) * 1000

        return graph


@lru_cache
def get_graph_planner() -> GraphPlanner:

    return GraphPlanner()