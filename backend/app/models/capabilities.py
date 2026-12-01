import math

from enum import Enum

from pydantic import (
    BaseModel,
    Field,
    model_validator
)


class ModelCapability(str, Enum):
    TEXT = "TEXT"
    REASONING = "REASONING"
    DOCUMENT = "DOCUMENT"
    VISION = "VISION"
    AUDIO = "AUDIO"
    STRUCTURED_OUTPUT = "STRUCTURED_OUTPUT"


class ModelTier(str, Enum):
    FAST = "FAST"
    STRONG = "STRONG"


class BillingUnit(str, Enum):
    TOKENS = "TOKENS"
    AUDIO_SECONDS = "AUDIO_SECONDS"


class ModelSpec(BaseModel):
    model_id: str
    provider: str = "groq"
    display_name: str
    model_tier: ModelTier

    capabilities: set[ModelCapability] = Field(
        default_factory=set
    )

    billing_unit: BillingUnit = (
        BillingUnit.TOKENS
    )

    context_limit: int | None = Field(
        gt=0
    )

    max_completion_tokens: int | None = Field(
        gt=0
    )

    input_token_price: float | None = Field(
        ge=0
    )

    output_token_price: float | None = Field(
        ge=0
    )

    image_estimated_tokens: int = Field(
        default=0,
        ge=0
    )

    audio_price_per_hour: float | None = Field(
        default=None,
        ge=0
    )

    audio_min_billable_seconds: float = Field(
        default=0.0,
        ge=0
    )

    enabled: bool = True

    @model_validator(mode="after")
    def validate_billing_configuration(self):

        token_fields = (
            self.context_limit,
            self.max_completion_tokens,
            self.input_token_price,
            self.output_token_price
        )

        if self.billing_unit == BillingUnit.TOKENS:

            if any(
                value is None
                for value in token_fields
            ):
                raise ValueError(
                    "Token-based models require "
                    "token limits and prices"
                )

            if self.audio_price_per_hour is not None:
                raise ValueError(
                    "Token-based models cannot use audio pricing"
                )

        elif self.billing_unit == BillingUnit.AUDIO_SECONDS:

            if self.audio_price_per_hour is None:
                raise ValueError(
                    "Audio models require duration-based pricing"
                )

            if ModelCapability.AUDIO not in self.capabilities:
                raise ValueError(
                    "Audio billing requires AUDIO capability"
                )

            if any(
                value is not None
                for value in token_fields
            ):
                raise ValueError(
                    "Duration-based models cannot use token pricing"
                )

        return self

    def supports(
        self,
        required_capabilities: set[ModelCapability]
    ) -> bool:

        return (
            self.enabled
            and required_capabilities.issubset(
                self.capabilities
            )
        )

    def estimate_cost(
        self,
        input_tokens: int,
        output_tokens: int
    ) -> float:

        if input_tokens < 0 or output_tokens < 0:
            raise ValueError(
                "Token counts cannot be negative"
            )

        if self.billing_unit != BillingUnit.TOKENS:
            raise ValueError(
                "Model requires duration-based cost estimation"
            )

        return (
            input_tokens * self.input_token_price
            + output_tokens * self.output_token_price
        )

    def estimate_audio_cost(
        self,
        duration_seconds: float
    ) -> float:

        if self.billing_unit != BillingUnit.AUDIO_SECONDS:
            raise ValueError(
                "Model requires token-based cost estimation"
            )

        if (
            not math.isfinite(duration_seconds)
            or duration_seconds <= 0
        ):
            raise ValueError(
                "Audio duration must be positive and finite"
            )

        billable_seconds = max(
            duration_seconds,
            self.audio_min_billable_seconds
        )

        return (
            billable_seconds
            / 3600
            * self.audio_price_per_hour
        )