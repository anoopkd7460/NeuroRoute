from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, field_validator


class Modality(str, Enum):
    TEXT = "TEXT"
    DOCUMENT = "DOCUMENT"
    IMAGE = "IMAGE"
    AUDIO = "AUDIO"


class Complexity(str, Enum):
    SIMPLE = "SIMPLE"
    MODERATE = "MODERATE"
    COMPLEX = "COMPLEX"


class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class ExecutionStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"
    BUDGET_EXCEEDED = "BUDGET_EXCEEDED"


class ExecutionConstraints(BaseModel):
    max_cost_usd: float = Field(
        default=0.01,
        ge=0,
        le=10
    )

    max_latency_seconds: float = Field(
        default=60,
        gt=0,
        le=600
    )

    max_output_tokens: int = Field(
        default=1024,
        gt=0,
        le=8192
    )

    allow_escalation: bool = True


class InferenceRequest(BaseModel):
    prompt: str = Field(
        min_length=1,
        max_length=20000
    )

    modality: Modality = Modality.TEXT

    document_ids: list[str] = Field(
        default_factory=list,
        max_length=20
    )

    constraints: ExecutionConstraints = Field(
        default_factory=ExecutionConstraints
    )

    @field_validator("prompt")
    @classmethod
    def validate_prompt(cls, value: str) -> str:

        value = value.strip()

        if not value:
            raise ValueError("Prompt cannot be empty")

        return value


class TokenUsage(BaseModel):
    input_tokens: int = Field(
        default=0,
        ge=0
    )

    output_tokens: int = Field(
        default=0,
        ge=0
    )

    total_tokens: int = Field(
        default=0,
        ge=0
    )


class ExecutionMetrics(BaseModel):
    latency_ms: float | None = Field(
        default=None,
        ge=0
    )

    estimated_cost_usd: float | None = Field(
        default=None,
        ge=0
    )

    token_usage: TokenUsage | None = None

    retry_count: int = Field(
        default=0,
        ge=0
    )

    escalation_count: int = Field(
        default=0,
        ge=0
    )

    max_cost_usd: float | None = Field(
        default=None,
        ge=0
    )

    accounted_cost_usd: float | None = Field(
        default=None,
        ge=0
    )

    remaining_budget_usd: float | None = Field(
        default=None,
        ge=0
    )

    budget_utilization: float | None = Field(
        default=None,
        ge=0
    )

    max_latency_seconds: float | None = Field(
        default=None,
        gt=0
    )

    remaining_time_seconds: float | None = Field(
        default=None,
        ge=0
    )

    total_attempts: int = Field(
        default=0,
        ge=0
    )

    unknown_attempts: int = Field(
        default=0,
        ge=0
    )

    cost_uncertain: bool = False

    budget_exceeded: bool = False

    deadline_exceeded: bool = False


class VerificationResult(BaseModel):
    passed: bool

    confidence_score: float = Field(
        ge=0,
        le=1
    )

    reasons: list[str] = Field(
        default_factory=list
    )

    escalation_required: bool = False


class InferenceResponse(BaseModel):
    success: bool

    execution_id: str

    status: ExecutionStatus

    answer: str | None = None

    route: str | None = None

    routing_reason: str | None = None

    selected_model: str | None = None

    complexity: Complexity | None = None

    risk_level: RiskLevel | None = None

    verification: VerificationResult | None = None

    metrics: ExecutionMetrics | None = None

    graph: dict[str, Any] = Field(
        default_factory=dict
    )

    sources: list[dict[str, Any]] = Field(
        default_factory=list
    )

    errors: list[str] = Field(
        default_factory=list
    )