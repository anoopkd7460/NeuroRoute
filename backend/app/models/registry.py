from functools import lru_cache

from app.core.config import (
    get_settings,
    Settings
)

from app.models.capabilities import (
    BillingUnit,
    ModelCapability,
    ModelSpec,
    ModelTier
)

from app.multimodal.config import (
    VISION_MODEL_ID,
    AUDIO_MODEL_ID,
    VISION_INPUT_PRICE_PER_MILLION,
    VISION_OUTPUT_PRICE_PER_MILLION,
    VISION_CONTEXT_LIMIT,
    VISION_MAX_OUTPUT_TOKENS,
    IMAGE_ESTIMATED_TOKENS,
    AUDIO_PRICE_PER_HOUR,
    AUDIO_MIN_BILLABLE_SECONDS
)


class ModelRegistry:

    def __init__(self):
        self._models: dict[str, ModelSpec] = {}

    def register(
        self,
        model: ModelSpec
    ) -> None:

        if model.model_id in self._models:
            raise ValueError(
                f"Model already registered: "
                f"{model.model_id}"
            )

        self._models[model.model_id] = model

    def get(
        self,
        model_id: str
    ) -> ModelSpec:

        if model_id not in self._models:
            raise KeyError(
                f"Model not registered: {model_id}"
            )

        return self._models[model_id]

    def list_models(
        self,
        enabled_only: bool = True
    ) -> list[ModelSpec]:

        models = list(
            self._models.values()
        )

        if enabled_only:

            models = [
                model
                for model in models
                if model.enabled
            ]

        return models

    def get_by_tier(
        self,
        tier: ModelTier
    ) -> list[ModelSpec]:

        return [
            model
            for model in self.list_models()
            if model.model_tier == tier
        ]

    def find_eligible(
        self,
        required_capabilities: set[ModelCapability]
    ) -> list[ModelSpec]:

        return [
            model
            for model in self.list_models()
            if model.supports(
                required_capabilities
            )
        ]

    def set_enabled(
        self,
        model_id: str,
        enabled: bool
    ) -> None:

        model = self.get(model_id)

        self._models[model_id] = model.model_copy(
            update={
                "enabled": enabled
            }
        )

    def __len__(self):
        return len(self._models)


def build_registry(
    settings: Settings
) -> ModelRegistry:

    registry = ModelRegistry()

    if settings.FAST_MODEL_ID:

        registry.register(
            ModelSpec(
                model_id=settings.FAST_MODEL_ID,
                display_name="Fast Model",
                model_tier=ModelTier.FAST,

                capabilities={
                    ModelCapability.TEXT,
                    ModelCapability.REASONING,
                    ModelCapability.DOCUMENT,
                    ModelCapability.STRUCTURED_OUTPUT
                },

                context_limit=(
                    settings.FAST_CONTEXT_LIMIT
                ),

                max_completion_tokens=(
                    settings.FAST_MAX_COMPLETION_TOKENS
                ),

                input_token_price=(
                    settings.FAST_INPUT_PRICE_PER_MILLION
                    / 1_000_000
                ),

                output_token_price=(
                    settings.FAST_OUTPUT_PRICE_PER_MILLION
                    / 1_000_000
                )
            )
        )

    if settings.STRONG_MODEL_ID:

        registry.register(
            ModelSpec(
                model_id=settings.STRONG_MODEL_ID,
                display_name="Strong Model",
                model_tier=ModelTier.STRONG,

                capabilities={
                    ModelCapability.TEXT,
                    ModelCapability.REASONING,
                    ModelCapability.DOCUMENT,
                    ModelCapability.STRUCTURED_OUTPUT
                },

                context_limit=(
                    settings.STRONG_CONTEXT_LIMIT
                ),

                max_completion_tokens=(
                    settings.STRONG_MAX_COMPLETION_TOKENS
                ),

                input_token_price=(
                    settings.STRONG_INPUT_PRICE_PER_MILLION
                    / 1_000_000
                ),

                output_token_price=(
                    settings.STRONG_OUTPUT_PRICE_PER_MILLION
                    / 1_000_000
                )
            )
        )

    if settings.VISION_MODEL_ID:

        if settings.VISION_MODEL_ID != VISION_MODEL_ID:
            raise ValueError(
                "Configured vision model does not match "
                "the validated multimodal provider"
            )

        registry.register(
            ModelSpec(
                model_id=settings.VISION_MODEL_ID,

                display_name="Qwen Vision Model",

                model_tier=ModelTier.STRONG,

                capabilities={
                    ModelCapability.VISION,
                    ModelCapability.REASONING
                },

                billing_unit=BillingUnit.TOKENS,

                context_limit=VISION_CONTEXT_LIMIT,

                max_completion_tokens=(
                    VISION_MAX_OUTPUT_TOKENS
                ),

                input_token_price=(
                    VISION_INPUT_PRICE_PER_MILLION
                    / 1_000_000
                ),

                output_token_price=(
                    VISION_OUTPUT_PRICE_PER_MILLION
                    / 1_000_000
                ),

                image_estimated_tokens=(
                    IMAGE_ESTIMATED_TOKENS
                )
            )
        )

    if settings.AUDIO_MODEL_ID:

        if settings.AUDIO_MODEL_ID != AUDIO_MODEL_ID:
            raise ValueError(
                "Configured audio model does not match "
                "the validated multimodal provider"
            )

        registry.register(
            ModelSpec(
                model_id=settings.AUDIO_MODEL_ID,

                display_name="Whisper Audio Transcription",

                model_tier=ModelTier.FAST,

                capabilities={
                    ModelCapability.AUDIO
                },

                billing_unit=(
                    BillingUnit.AUDIO_SECONDS
                ),

                context_limit=None,

                max_completion_tokens=None,

                input_token_price=None,

                output_token_price=None,

                audio_price_per_hour=(
                    AUDIO_PRICE_PER_HOUR
                ),

                audio_min_billable_seconds=(
                    AUDIO_MIN_BILLABLE_SECONDS
                )
            )
        )

    return registry


@lru_cache
def get_model_registry() -> ModelRegistry:

    return build_registry(
        get_settings()
    )