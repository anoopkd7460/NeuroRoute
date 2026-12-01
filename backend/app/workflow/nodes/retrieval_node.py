from app.api.schemas.graph import (
    GraphNode,
    NodeStatus,
    NodeType
)

from app.core.config import get_settings
from app.core.exceptions import NeuroRouteError

from app.retrieval.document_service import (
    get_document_service
)

from app.retrieval.hybrid_retriever import (
    HybridRetriever
)

from app.workflow.state import (
    NodeResult,
    WorkflowState
)


class RetrievalNode:

    def __init__(self):
        self.settings = get_settings()

        self.hybrid = HybridRetriever()

    def execute(
        self,
        state: WorkflowState,
        node: GraphNode
    ) -> NodeResult:

        request = state["request"]

        if state["budget"].remaining_time() <= 0:
            return NodeResult(
                node_id=node.node_id,
                status=NodeStatus.FAILED,
                error="Retrieval deadline exceeded"
            )

        try:

            if node.node_type == (
                NodeType.VECTOR_RETRIEVAL
            ):

                hits = (
                    get_document_service()
                    .search_vector(
                        query=request.prompt,
                        document_ids=request.document_ids,
                        top_k=self.settings.VECTOR_TOP_K
                    )
                )

            elif node.node_type == (
                NodeType.KEYWORD_RETRIEVAL
            ):

                hits = (
                    get_document_service()
                    .search_keyword(
                        query=request.prompt,
                        document_ids=request.document_ids,
                        top_k=self.settings.BM25_TOP_K
                    )
                )

            elif node.node_type == (
                NodeType.RETRIEVAL_FUSION
            ):

                vector = state["results"][
                    "vector_retrieval"
                ]

                keyword = state["results"][
                    "keyword_retrieval"
                ]

                hits = self.hybrid.fuse(
                    vector_hits=vector.retrieval_hits,
                    keyword_hits=keyword.retrieval_hits,
                    top_k=self.settings.HYBRID_TOP_K
                )

                if not hits:
                    return NodeResult(
                        node_id=node.node_id,
                        status=NodeStatus.FAILED,
                        error="No document evidence retrieved"
                    )

            else:

                return NodeResult(
                    node_id=node.node_id,
                    status=NodeStatus.FAILED,
                    error="Unsupported retrieval node"
                )

            if (
                state["budget"].remaining_time()
                <= 0
            ):
                return NodeResult(
                    node_id=node.node_id,
                    status=NodeStatus.FAILED,
                    error="Retrieval deadline exceeded"
                )

            return NodeResult(
                node_id=node.node_id,
                status=NodeStatus.SUCCESS,
                retrieval_hits=hits
            )

        except NeuroRouteError as exc:
            return NodeResult(
                node_id=node.node_id,
                status=NodeStatus.FAILED,
                error=exc.message
            )

        except Exception as exc:
            return NodeResult(
                node_id=node.node_id,
                status=NodeStatus.FAILED,
                error=(
                    "Document retrieval failed: "
                    f"{type(exc).__name__}"
                )
            )