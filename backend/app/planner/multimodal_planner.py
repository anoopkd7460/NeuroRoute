from time import perf_counter

from app.api.schemas.graph import (
    EdgeCondition,
    ExecutionGraph,
    GraphEdge,
    NodeType
)

from app.api.schemas.inference import (
    Modality,
    Complexity
)

from app.api.schemas.multimodal import (
    MultimodalInferenceRequest
)

from app.core.config import get_settings

from app.core.exceptions import (
    BudgetExceededError,
    InvalidRequestError,
    NeuroRouteError
)

from app.intelligence.request_analyzer import (
    RequestAnalysis
)

from app.models.capabilities import (
    BillingUnit,
    ModelCapability
)

from app.multimodal.media import (
    ImageInput,
    AudioInput
)

from app.planner.graph_validator import GraphValidator
from app.planner.node_registry import NodeRegistry
from app.planner.routing_policy import RoutingPolicy


class MultimodalPlanner:

    def __init__(
        self,
        routing_policy: RoutingPolicy
    ):

        self.routing_policy = routing_policy
        self.registry = routing_policy.registry
        self.settings = get_settings()
        self.nodes = NodeRegistry()
        self.validator = GraphValidator()

    def plan(
        self,
        request: MultimodalInferenceRequest,
        analysis: RequestAnalysis
    ) -> ExecutionGraph:

        started_at = perf_counter()

        if request.modality == Modality.IMAGE:

            graph = self.plan_image(
                request,
                analysis
            )

        elif request.modality == Modality.AUDIO:

            graph = self.plan_audio(
                request,
                analysis
            )

        else:

            raise InvalidRequestError(
                "Unsupported multimodal modality"
            )

        validation = self.validator.validate(graph)

        if not validation.valid:

            raise NeuroRouteError(
                message="; ".join(
                    validation.errors
                ),
                code="INVALID_EXECUTION_GRAPH",
                status_code=500
            )

        graph.metadata["topological_order"] = (
            validation.topological_order
        )

        graph.planning_latency_ms = (
            perf_counter() - started_at
        ) * 1000

        return graph

    def common_metadata(
        self,
        request,
        analysis
    ):

        return {
            "task_category": analysis.task_category.value,
            "complexity": analysis.complexity.value,
            "risk_level": analysis.risk_level.value,
            "modality": request.modality.value,
            "retrieval_required": False,
            "media": (
                request.get_media_metadata()
                .model_dump(mode="json")
            ),
            "max_cost_usd": (
                request.constraints.max_cost_usd
            ),
            "max_latency_seconds": (
                request.constraints.max_latency_seconds
            ),
            "verification_mode": "STANDARD"
        }

    def verification_node(
        self,
        node_id,
        dependency
    ):

        return self.nodes.create_node(
            node_id=node_id,

            node_type=NodeType.VERIFICATION,

            dependencies=[dependency],

            configuration={
                "mode": "STANDARD",
                "threshold": (
                    self.settings.VERIFICATION_THRESHOLD
                )
            }
        )

    def plan_image(
        self,
        request,
        analysis
    ) -> ExecutionGraph:

        if not isinstance(
            request.media,
            ImageInput
        ):

            raise InvalidRequestError(
                "Validated image input is required"
            )

        eligible = [
            model
            for model in self.registry.find_eligible(
                analysis.required_capabilities
            )
            if model.billing_unit == BillingUnit.TOKENS
        ]

        if not eligible:

            raise InvalidRequestError(
                "No enabled vision model is available"
            )

        candidates = []

        output_tokens = (
            request.constraints.max_output_tokens
        )

        for model in eligible:

            input_tokens = (
                analysis.estimated_input_tokens
                + 256
                + model.image_estimated_tokens
            )

            if (
                output_tokens > model.max_completion_tokens
                or input_tokens + output_tokens
                > model.context_limit
            ):
                continue

            cost = model.estimate_cost(
                input_tokens,
                output_tokens
            )

            candidates.append(
                (model, input_tokens, cost)
            )

        if not candidates:

            raise InvalidRequestError(
                "No vision model fits the context limits"
            )

        affordable = [
            item for item in candidates
            if item[2] <= request.constraints.max_cost_usd
        ]

        if not affordable:

            raise BudgetExceededError(
                "Vision inference exceeds the request budget"
            )

        model, input_tokens, cost = min(
            affordable,
            key=lambda item: item[2]
        )

        nodes = [
            self.nodes.create_node(
                "start",
                NodeType.START
            ),

            self.nodes.create_node(
                "media_validation",
                NodeType.MEDIA_VALIDATION,
                dependencies=["start"]
            ),

            self.nodes.create_node(
                "primary_inference",
                NodeType.VISION_INFERENCE,

                model_id=model.model_id,

                dependencies=["media_validation"],

                estimated_cost=cost,

                configuration={
                    "estimated_input_tokens": input_tokens,
                    "max_output_tokens": output_tokens
                }
            ),

            self.verification_node(
                "verification",
                "primary_inference"
            ),

            self.nodes.create_node(
                "end",
                NodeType.TERMINATION,
                dependencies=["verification"]
            )
        ]

        edges = [
            GraphEdge(
                source=left.node_id,
                target=right.node_id
            )
            for left, right in zip(
                nodes,
                nodes[1:]
            )
        ]

        metadata = self.common_metadata(
            request,
            analysis
        )

        metadata["eligible_models"] = [
            item[0].model_id
            for item in affordable
        ]

        return ExecutionGraph(
            nodes=nodes,
            edges=edges,
            route="IMAGE",

            routing_reason=(
                "Selected an eligible vision model "
                "within the estimated request budget"
            ),

            selected_model=model.model_id,
            estimated_cost=cost,
            estimated_max_path_cost=cost,
            metadata=metadata
        )

    def plan_audio(
        self,
        request,
        analysis
    ) -> ExecutionGraph:

        if not isinstance(
            request.media,
            AudioInput
        ):

            raise InvalidRequestError(
                "Validated audio input is required"
            )

        audio_models = [
            model
            for model in self.registry.find_eligible({
                ModelCapability.AUDIO
            })
            if model.billing_unit
            == BillingUnit.AUDIO_SECONDS
        ]

        if not audio_models:

            raise InvalidRequestError(
                "No enabled transcription model is available"
            )

        transcription_model = min(
            audio_models,
            key=lambda model: model.estimate_audio_cost(
                request.media.duration_seconds
            )
        )

        transcription_cost = (
            transcription_model.estimate_audio_cost(
                request.media.duration_seconds
            )
        )

        remaining_budget = (
            request.constraints.max_cost_usd
            - transcription_cost
        )

        if remaining_budget <= 0:

            raise BudgetExceededError(
                "Insufficient budget for transcription "
                "and answer generation"
            )

        required_capabilities = {
            ModelCapability.TEXT
        }

        if analysis.complexity == Complexity.COMPLEX:

            required_capabilities.add(
                ModelCapability.REASONING
            )

        estimated_transcript_tokens = max(
            64,
            int(
                request.media.duration_seconds
                * 12
            )
        )

        answer_analysis = analysis.model_copy(
            update={
                "modality": Modality.TEXT,

                "required_capabilities": (
                    required_capabilities
                ),

                "estimated_input_tokens": (
                    analysis.estimated_input_tokens
                    + estimated_transcript_tokens
                    + 128
                ),

                "constraints": (
                    request.constraints.model_copy(
                        update={
                            "max_cost_usd": remaining_budget
                        }
                    )
                )
            }
        )

        decision = self.routing_policy.select(
            answer_analysis
        )

        nodes = [
            self.nodes.create_node(
                "start",
                NodeType.START
            ),

            self.nodes.create_node(
                "media_validation",
                NodeType.MEDIA_VALIDATION,
                dependencies=["start"]
            ),

            self.nodes.create_node(
                "audio_transcription",
                NodeType.AUDIO_TRANSCRIPTION,

                model_id=transcription_model.model_id,

                dependencies=["media_validation"],

                estimated_cost=transcription_cost,

                configuration={
                    "duration_seconds": (
                        request.media.duration_seconds
                    )
                }
            ),

            self.nodes.create_node(
                "primary_inference",
                NodeType.MODEL_INFERENCE,

                model_id=(
                    decision.selected_model.model_id
                ),

                dependencies=["audio_transcription"],

                estimated_cost=decision.estimated_cost,

                configuration={
                    "modality": "AUDIO",
                    "estimated_input_tokens": (
                        decision.estimated_input_tokens
                    )
                }
            ),

            self.verification_node(
                "verification",
                "primary_inference"
            )
        ]

        edges = [
            GraphEdge(
                source=left.node_id,
                target=right.node_id
            )
            for left, right in zip(
                nodes,
                nodes[1:]
            )
        ]

        escalation = decision.escalation_model

        if escalation is not None:

            nodes.extend([
                self.nodes.create_node(
                    "escalation",
                    NodeType.ESCALATION,

                    model_id=escalation.model_id,

                    dependencies=["verification"],

                    estimated_cost=(
                        decision.escalation_estimated_cost
                    )
                ),

                self.verification_node(
                    "final_verification",
                    "escalation"
                ),

                self.nodes.create_node(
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
            ])

            edges.extend([
                GraphEdge(
                    source="verification",
                    target="end",
                    condition=EdgeCondition.PASSED
                ),

                GraphEdge(
                    source="verification",
                    target="escalation",
                    condition=EdgeCondition.FAILED
                ),

                GraphEdge(
                    source="escalation",
                    target="final_verification"
                ),

                GraphEdge(
                    source="final_verification",
                    target="end"
                )
            ])

        else:

            nodes.append(
                self.nodes.create_node(
                    "end",
                    NodeType.TERMINATION,
                    dependencies=["verification"]
                )
            )

            edges.append(
                GraphEdge(
                    source="verification",
                    target="end"
                )
            )

        primary_cost = (
            transcription_cost
            + decision.estimated_cost
        )

        metadata = self.common_metadata(
            request,
            analysis
        )

        metadata.update({
            "transcription_model": (
                transcription_model.model_id
            ),

            "estimated_transcription_cost": (
                transcription_cost
            ),

            "eligible_models": (
                decision.eligible_models
            )
        })

        return ExecutionGraph(
            nodes=nodes,
            edges=edges,
            route="AUDIO",

            routing_reason=(
                "Audio transcription followed by "
                "budget-aware answer inference. "
                + decision.reason
            ),

            selected_model=(
                decision.selected_model.model_id
            ),

            escalation_model=(
                escalation.model_id
                if escalation is not None
                else None
            ),

            estimated_cost=primary_cost,

            estimated_max_path_cost=(
                primary_cost
                + decision.escalation_estimated_cost
            ),

            metadata=metadata
        )