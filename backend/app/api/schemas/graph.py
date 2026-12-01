from enum import Enum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field


class NodeType(str, Enum):
    START = "START"
    MEDIA_VALIDATION = "MEDIA_VALIDATION"
    AUDIO_TRANSCRIPTION = "AUDIO_TRANSCRIPTION"
    VISION_INFERENCE = "VISION_INFERENCE"
    MODEL_INFERENCE = "MODEL_INFERENCE"
    VECTOR_RETRIEVAL = "VECTOR_RETRIEVAL"
    KEYWORD_RETRIEVAL = "KEYWORD_RETRIEVAL"
    RETRIEVAL_FUSION = "RETRIEVAL_FUSION"
    VERIFICATION = "VERIFICATION"
    ESCALATION = "ESCALATION"
    TERMINATION = "TERMINATION"


class EdgeCondition(str, Enum):
    ALWAYS = "ALWAYS"
    PASSED = "PASSED"
    FAILED = "FAILED"


class NodeStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    SUCCESS = "SUCCESS"
    FAILED = "FAILED"
    SKIPPED = "SKIPPED"
    BUDGET_EXCEEDED = "BUDGET_EXCEEDED"


class GraphNode(BaseModel):
    node_id: str = Field(min_length=1)
    node_type: NodeType
    display_name: str
    model_id: str | None = None

    configuration: dict[str, Any] = Field(
        default_factory=dict
    )

    dependencies: list[str] = Field(
        default_factory=list
    )

    estimated_cost: float = Field(
        default=0.0,
        ge=0
    )

    status: NodeStatus = NodeStatus.PENDING


class GraphEdge(BaseModel):
    source: str
    target: str

    condition: EdgeCondition = (
        EdgeCondition.ALWAYS
    )


class ExecutionGraph(BaseModel):

    graph_id: str = Field(
        default_factory=lambda: str(uuid4())
    )

    nodes: list[GraphNode] = Field(
        default_factory=list
    )

    edges: list[GraphEdge] = Field(
        default_factory=list
    )

    entry_node: str = "start"
    terminal_node: str = "end"
    route: str
    routing_reason: str
    selected_model: str
    escalation_model: str | None = None

    estimated_cost: float = Field(
        default=0.0,
        ge=0
    )

    estimated_max_path_cost: float = Field(
        default=0.0,
        ge=0
    )

    planning_latency_ms: float = Field(
        default=0.0,
        ge=0
    )

    metadata: dict[str, Any] = Field(
        default_factory=dict
    )


class GraphValidationResult(BaseModel):
    valid: bool

    errors: list[str] = Field(
        default_factory=list
    )

    topological_order: list[str] = Field(
        default_factory=list
    )