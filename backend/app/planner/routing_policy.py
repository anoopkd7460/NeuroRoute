from app.optimization.adaptive_policy import AdaptivePolicy
from app.storage.performance_store import PerformanceStore
from app.core.logging import get_logger

logger = get_logger(__name__)

from pydantic import BaseModel, Field

from app.api.schemas.inference import (
    Complexity,
    RiskLevel
)

from app.core.config import get_settings

from app.core.exceptions import (
    BudgetExceededError,
    InvalidRequestError
)

from app.intelligence.request_analyzer import (
    RequestAnalysis
)

from app.models.capabilities import (
    ModelSpec,
    ModelTier
)

from app.models.registry import (
    ModelRegistry,
    get_model_registry
)


class RoutingDecision(BaseModel):
    selected_model: ModelSpec

    escalation_model: ModelSpec | None = None

    reason: str

    estimated_cost: float = Field(ge=0)

    escalation_estimated_cost: float = Field(
        default=0.0,
        ge=0
    )

    eligible_models: list[str] = Field(
        default_factory=list
    )

    estimated_input_tokens: int = Field(gt=0)

    estimated_escalation_input_tokens: int = Field(
        default=0,
        ge=0
    )


class RoutingPolicy:

    def __init__(
        self,
        registry: ModelRegistry | None = None,
        performance_store: PerformanceStore | None = None
    ):
        self.registry = (
            registry
            if registry is not None
            else get_model_registry()
        )

        self.settings = get_settings()

        self.adaptive_policy = (
            AdaptivePolicy(performance_store)
            if performance_store is not None
            else None
        )

    def estimate_input_tokens(
        self,
        analysis: RequestAnalysis
    ) -> int:

        tokens = (
            analysis.estimated_input_tokens
            + 128
        )

        if analysis.retrieval_required:
            tokens += (
                self.settings.HYBRID_TOP_K
                * self.settings.CHUNK_SIZE
                + 3
            ) // 4

        return tokens

    @staticmethod
    def fits_context(
        model: ModelSpec,
        input_tokens: int,
        output_tokens: int
    ) -> bool:

        return (
            output_tokens
            <= model.max_completion_tokens
            and input_tokens + output_tokens
            <= model.context_limit
        )

    def select(
        self,
        analysis: RequestAnalysis
    ) -> RoutingDecision:

        constraints = analysis.constraints

        input_tokens = self.estimate_input_tokens(
            analysis
        )

        output_tokens = constraints.max_output_tokens

        eligible = self.registry.find_eligible(
            analysis.required_capabilities
        )

        if not eligible:
            raise InvalidRequestError(
                "No enabled model supports the "
                "required capabilities"
            )

        if analysis.risk_level == RiskLevel.HIGH:
            eligible = [
                model for model in eligible
                if model.model_tier == ModelTier.STRONG
            ]

            if not eligible:
                raise InvalidRequestError(
                    "High-risk request requires "
                    "an eligible strong model"
                )

        eligible = [
            model for model in eligible
            if self.fits_context(
                model,
                input_tokens,
                output_tokens
            )
        ]

        if not eligible:
            raise InvalidRequestError(
                "No eligible model fits the "
                "requested context and output limits"
            )

        def estimated_cost(model: ModelSpec):
            return model.estimate_cost(
                input_tokens,
                output_tokens
            )

        affordable = [
            model for model in eligible
            if estimated_cost(model)
            <= constraints.max_cost_usd
        ]

        if not affordable:
            raise BudgetExceededError(
                "No eligible model fits the "
                "estimated request budget"
            )

        preferred_tier = (
            ModelTier.STRONG
            if (
                analysis.complexity
                == Complexity.COMPLEX
                or analysis.risk_level
                == RiskLevel.HIGH
            )
            else ModelTier.FAST
        )

        preferred = [
            model for model in affordable
            if model.model_tier == preferred_tier
        ]

        if preferred:
            selected = min(
                preferred,
                key=estimated_cost
            )

            reason = (
                f"Selected {selected.model_tier.value} "
                f"model for "
                f"{analysis.complexity.value} "
                f"complexity and "
                f"{analysis.risk_level.value} risk"
            )

        else:
            selected = min(
                affordable,
                key=estimated_cost
            )

            reason = (
                f"Preferred {preferred_tier.value} "
                f"tier unavailable under current "
                f"capability, context or budget "
                f"constraints; selected "
                f"{selected.model_tier.value}"
            )

        if self.adaptive_policy is not None:

            try:

                adaptive = self.adaptive_policy.choose(
                    analysis=analysis,
                    candidates=affordable,
                    baseline_model=selected
                )

                if adaptive is not None:

                    selected = next(
                        model for model in affordable
                        if model.model_id == adaptive.model_id
                    )

                    reason = (
                        f"Adaptive routing selected "
                        f"{selected.model_id}; "
                        f"optimization score="
                        f"{adaptive.score:.4f}; "
                        f"historical observations="
                        f"{adaptive.observations}"
                    )

            except Exception:

                logger.warning(
                    "Adaptive routing unavailable; "
                    "using rule-based selection"
                )

        primary_cost = estimated_cost(selected)

        escalation_model = None

        escalation_cost = 0.0

        escalation_input_tokens = (
            input_tokens
            + output_tokens
            + 128
        )

        if (
            selected.model_tier == ModelTier.FAST
            and constraints.allow_escalation
            and self.settings.MAX_ESCALATIONS > 0
        ):
            alternatives = []

            for model in eligible:

                if model.model_tier != ModelTier.STRONG:
                    continue

                if not self.fits_context(
                    model,
                    escalation_input_tokens,
                    output_tokens
                ):
                    continue

                cost = model.estimate_cost(
                    escalation_input_tokens,
                    output_tokens
                )

                if (
                    primary_cost + cost
                    <= constraints.max_cost_usd
                ):
                    alternatives.append(
                        (model, cost)
                    )

            if alternatives:
                escalation_model, escalation_cost = min(
                    alternatives,
                    key=lambda item: item[1]
                )

        return RoutingDecision(
            selected_model=selected,

            escalation_model=escalation_model,

            reason=reason,

            estimated_cost=primary_cost,

            escalation_estimated_cost=escalation_cost,

            eligible_models=[
                model.model_id
                for model in affordable
            ],

            estimated_input_tokens=input_tokens,

            estimated_escalation_input_tokens=(
                escalation_input_tokens
                if escalation_model is not None
                else 0
            )
        )