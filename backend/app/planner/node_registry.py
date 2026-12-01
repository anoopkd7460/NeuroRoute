from typing import Any

from pydantic import BaseModel

from app.api.schemas.graph import (
    GraphNode,
    NodeType
)


class NodeDefinition(BaseModel):
    node_type: NodeType
    display_name: str
    requires_model: bool = False


class NodeRegistry:

    def __init__(self):

        self._definitions = {
            NodeType.START: NodeDefinition(
                node_type=NodeType.START,
                display_name="Start"
            ),

            NodeType.MEDIA_VALIDATION: NodeDefinition(
                node_type=NodeType.MEDIA_VALIDATION,
                display_name="Media Validation"
            ),

            NodeType.AUDIO_TRANSCRIPTION: NodeDefinition(
                node_type=NodeType.AUDIO_TRANSCRIPTION,
                display_name="Audio Transcription",
                requires_model=True
            ),

            NodeType.VISION_INFERENCE: NodeDefinition(
                node_type=NodeType.VISION_INFERENCE,
                display_name="Vision Inference",
                requires_model=True
            ),

            NodeType.MODEL_INFERENCE: NodeDefinition(
                node_type=NodeType.MODEL_INFERENCE,
                display_name="Model Inference",
                requires_model=True
            ),

            NodeType.VECTOR_RETRIEVAL: NodeDefinition(
                node_type=NodeType.VECTOR_RETRIEVAL,
                display_name="Vector Retrieval"
            ),

            NodeType.KEYWORD_RETRIEVAL: NodeDefinition(
                node_type=NodeType.KEYWORD_RETRIEVAL,
                display_name="BM25 Retrieval"
            ),

            NodeType.RETRIEVAL_FUSION: NodeDefinition(
                node_type=NodeType.RETRIEVAL_FUSION,
                display_name="RRF Fusion"
            ),

            NodeType.VERIFICATION: NodeDefinition(
                node_type=NodeType.VERIFICATION,
                display_name="Response Verification"
            ),

            NodeType.ESCALATION: NodeDefinition(
                node_type=NodeType.ESCALATION,
                display_name="Model Escalation",
                requires_model=True
            ),

            NodeType.TERMINATION: NodeDefinition(
                node_type=NodeType.TERMINATION,
                display_name="Final Response"
            )
        }

    def get(
        self,
        node_type: NodeType
    ) -> NodeDefinition:

        return self._definitions[node_type]

    def list_types(self) -> list[NodeType]:

        return list(self._definitions)

    def create_node(
        self,
        node_id: str,
        node_type: NodeType,
        model_id: str | None = None,
        display_name: str | None = None,
        dependencies: list[str] | None = None,
        configuration: dict[str, Any] | None = None,
        estimated_cost: float = 0.0
    ) -> GraphNode:

        definition = self.get(node_type)

        if definition.requires_model and not model_id:

            raise ValueError(
                f"{node_type.value} requires a model ID"
            )

        return GraphNode(
            node_id=node_id,
            node_type=node_type,

            display_name=(
                display_name
                or definition.display_name
            ),

            model_id=model_id,

            dependencies=dependencies or [],

            configuration=configuration or {},

            estimated_cost=estimated_cost
        )