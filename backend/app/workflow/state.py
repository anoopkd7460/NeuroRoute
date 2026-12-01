from typing import Annotated, TypedDict
from uuid import uuid4

from pydantic import BaseModel, Field

from app.api.schemas.graph import (
    ExecutionGraph,
    NodeStatus
)

from app.api.schemas.inference import (
    InferenceRequest,
    InferenceResponse,
    TokenUsage,
    VerificationResult
)

from app.core.config import get_settings

from app.intelligence.request_analyzer import (
    RequestAnalysis
)

from app.optimization.budget_manager import (
    BudgetManager
)

from app.retrieval.schemas import RetrievalHit


class NodeResult(BaseModel):
    node_id: str
    status: NodeStatus
    content: str | None = None
    model_id: str | None = None
    token_usage: TokenUsage | None = None

    latency_ms: float = Field(
        default=0.0,
        ge=0
    )

    estimated_cost: float | None = None
    retry_count: int = 0
    finish_reason: str | None = None
    verification: VerificationResult | None = None
    error: str | None = None

    retrieval_hits: list[RetrievalHit] = Field(
        default_factory=list
    )


def merge_results(
    existing: dict[str, NodeResult],
    incoming: dict[str, NodeResult]
) -> dict[str, NodeResult]:

    return {
        **existing,
        **incoming
    }


class WorkflowState(TypedDict):
    execution_id: str
    request: InferenceRequest
    analysis: RequestAnalysis
    plan: ExecutionGraph

    results: Annotated[
        dict[str, NodeResult],
        merge_results
    ]

    started_at: float
    budget: BudgetManager


class WorkflowResult(InferenceResponse):

    node_results: dict[str, NodeResult] = Field(
        default_factory=dict
    )

    completed_nodes: list[str] = Field(
        default_factory=list
    )

    failed_nodes: list[str] = Field(
        default_factory=list
    )

    skipped_nodes: list[str] = Field(
        default_factory=list
    )


def create_initial_state(
    request: InferenceRequest,
    analysis: RequestAnalysis,
    plan: ExecutionGraph,
    started_at: float
) -> WorkflowState:

    settings = get_settings()

    budget = BudgetManager(
        max_cost_usd=(
            request.constraints.max_cost_usd
        ),
        max_latency_seconds=min(
            request.constraints.max_latency_seconds,
            settings.EXECUTION_TIMEOUT_SECONDS
        ),
        started_at=started_at
    )

    return {
        "execution_id": str(uuid4()),
        "request": request,
        "analysis": analysis,
        "plan": plan,
        "results": {},
        "started_at": started_at,
        "budget": budget
    }