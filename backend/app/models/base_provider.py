from abc import ABC, abstractmethod

from pydantic import BaseModel, Field

from app.api.schemas.inference import TokenUsage


class ModelMessage(BaseModel):
    role: str
    content: str


class ModelRequest(BaseModel):
    model_id: str

    messages: list[ModelMessage] = Field(
        min_length=1
    )

    max_output_tokens: int = Field(
        default=1024,
        gt=0
    )

    temperature: float = Field(
        default=0.2,
        ge=0,
        le=2
    )

    timeout_seconds: float = Field(
        default=60,
        gt=0
    )


class ModelResponse(BaseModel):
    model_id: str
    provider: str
    content: str

    token_usage: TokenUsage | None = None

    latency_ms: float = Field(ge=0)

    finish_reason: str | None = None


class BaseProvider(ABC):

    @abstractmethod
    def generate(
        self,
        request: ModelRequest
    ) -> ModelResponse:
        raise NotImplementedError

    @abstractmethod
    def list_models(self) -> list[str]:
        raise NotImplementedError

    def is_available(self, model_id: str) -> bool:
        return model_id in self.list_models()