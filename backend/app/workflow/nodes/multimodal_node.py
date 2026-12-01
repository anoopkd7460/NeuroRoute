from time import perf_counter

from app.api.schemas.graph import (
    GraphNode,
    NodeStatus,
    NodeType
)

from app.api.schemas.multimodal import (
    MultimodalInferenceRequest
)

from app.core.exceptions import (
    BudgetExceededError,
    NeuroRouteError
)

from app.models.capabilities import (
    BillingUnit,
    ModelCapability
)

from app.models.registry import ModelRegistry

from app.multimodal.media import (
    ImageInput,
    AudioInput
)

from app.multimodal.provider import (
    MultimodalProvider
)

from app.workflow.state import (
    NodeResult,
    WorkflowState
)


class MultimodalNode:

    def __init__(
        self,
        registry: ModelRegistry,
        provider_factory=None
    ):

        self.registry = registry

        self.provider_factory = (
            provider_factory
            if provider_factory is not None
            else MultimodalProvider
        )

    def execute(
        self,
        state: WorkflowState,
        node: GraphNode
    ) -> NodeResult:

        started_at = perf_counter()

        request = state["request"]
        budget = state["budget"]

        def result(
            status,
            error=None,
            **kwargs
        ):

            return NodeResult(
                node_id=node.node_id,
                model_id=node.model_id,
                status=status,

                latency_ms=(
                    perf_counter() - started_at
                ) * 1000,

                error=error,

                **kwargs
            )

        if not isinstance(
            request,
            MultimodalInferenceRequest
        ):

            return result(
                NodeStatus.FAILED,
                "Validated multimodal request is required"
            )

        if budget.remaining_time() <= 0:

            return result(
                NodeStatus.FAILED,
                "Execution deadline exceeded"
            )

        if node.node_type == NodeType.MEDIA_VALIDATION:

            return result(
                NodeStatus.SUCCESS
            )

        model = self.registry.get(node.model_id)

        media = request.media

        is_image = (
            node.node_type == NodeType.VISION_INFERENCE
        )

        is_audio = (
            node.node_type == NodeType.AUDIO_TRANSCRIPTION
        )

        if is_image:

            if (
                not isinstance(media, ImageInput)
                or not model.supports({
                    ModelCapability.VISION
                })
                or model.billing_unit != BillingUnit.TOKENS
            ):

                return result(
                    NodeStatus.FAILED,
                    "Invalid vision model or image input"
                )

            input_tokens = (
                (len(request.prompt.encode("utf-8")) + 3)
                // 4
                + 256
                + model.image_estimated_tokens
            )

            output_tokens = (
                request.constraints.max_output_tokens
            )

            if (
                output_tokens > model.max_completion_tokens
                or input_tokens + output_tokens
                > model.context_limit
            ):

                return result(
                    NodeStatus.FAILED,
                    "Vision context limit exceeded"
                )

            estimated_cost = max(
                node.estimated_cost,

                model.estimate_cost(
                    input_tokens,
                    output_tokens
                )
            )

        elif is_audio:

            if (
                not isinstance(media, AudioInput)
                or not model.supports({
                    ModelCapability.AUDIO
                })
                or model.billing_unit
                != BillingUnit.AUDIO_SECONDS
            ):

                return result(
                    NodeStatus.FAILED,
                    "Invalid audio model or audio input"
                )

            estimated_cost = (
                model.estimate_audio_cost(
                    media.duration_seconds
                )
            )

        else:

            return result(
                NodeStatus.FAILED,
                "Unsupported multimodal node"
            )

        try:

            reservation = budget.reserve(
                node_id=node.node_id,
                model_id=model.model_id,
                estimated_cost_usd=estimated_cost
            )

        except BudgetExceededError as exc:

            return result(
                NodeStatus.BUDGET_EXCEEDED,
                exc.message
            )

        except NeuroRouteError as exc:

            return result(
                NodeStatus.FAILED,
                exc.message
            )

        provider = None

        try:

            provider = self.provider_factory()

        except Exception:

            budget.release(
                reservation.reservation_id
            )

            return result(
                NodeStatus.FAILED,
                "Multimodal provider initialization failed"
            )

        try:

            timeout = budget.remaining_time()

            if timeout <= 0:

                budget.release(
                    reservation.reservation_id
                )

                return result(
                    NodeStatus.FAILED,
                    "Execution deadline exceeded"
                )

            try:

                if is_image:

                    response = provider.analyze_image(
                        prompt=request.prompt,
                        image=media,

                        max_output_tokens=(
                            request.constraints.max_output_tokens
                        ),

                        timeout_seconds=timeout
                    )

                    content = response.content
                    usage = response.token_usage
                    finish_reason = response.finish_reason

                    cost = (
                        model.estimate_cost(
                            usage.input_tokens,
                            usage.output_tokens
                        )
                        if usage is not None
                        else None
                    )

                else:

                    response = provider.transcribe_audio(
                        audio=media,
                        timeout_seconds=timeout,
                        language=request.audio_language
                    )

                    content = response.text
                    usage = None
                    finish_reason = "stop"

                    cost = model.estimate_audio_cost(
                        media.duration_seconds
                    )

                if (
                    response.model_id != model.model_id
                    or not content
                    or not content.strip()
                ):

                    raise ValueError(
                        "Invalid multimodal provider response"
                    )

            except Exception as exc:

                budget.reconcile(
                    reservation_id=(
                        reservation.reservation_id
                    ),

                    actual_cost_usd=None,
                    token_usage=None,
                    successful=False
                )

                return result(
                    NodeStatus.FAILED,

                    getattr(
                        exc,
                        "message",
                        f"Multimodal inference failed: "
                        f"{type(exc).__name__}"
                    )
                )

            budget.reconcile(
                reservation_id=(
                    reservation.reservation_id
                ),

                actual_cost_usd=cost,
                token_usage=usage,
                successful=True
            )

            if budget.budget_exceeded:

                return result(
                    NodeStatus.BUDGET_EXCEEDED,
                    "Multimodal usage exceeded the budget",
                    estimated_cost=cost
                )

            if budget.remaining_time() <= 0:

                return result(
                    NodeStatus.FAILED,
                    "Multimodal execution exceeded the deadline",
                    estimated_cost=cost
                )

            return result(
                NodeStatus.SUCCESS,
                content=content,
                token_usage=usage,
                finish_reason=finish_reason,
                estimated_cost=cost
            )

        finally:

            try:
                provider.close()
            except Exception:
                pass