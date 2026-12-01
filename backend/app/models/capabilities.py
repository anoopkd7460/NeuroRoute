from enum import Enum

from pydantic import BaseModel, Field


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


class ModelSpec(BaseModel):
    model_id: str
    provider: str = "groq"
    display_name: str
    model_tier: ModelTier

    capabilities: set[ModelCapability] = Field(
        default_factory=set
    )

    context_limit: int = Field(gt=0)

    max_completion_tokens: int = Field(gt=0)

    input_token_price: float = Field(ge=0)
    output_token_price: float = Field(ge=0)

    enabled: bool = True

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
            raise ValueError("Token counts cannot be negative")

        return (
            input_tokens * self.input_token_price
            + output_tokens * self.output_token_price
        )