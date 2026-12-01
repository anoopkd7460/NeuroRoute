from app.api.schemas.graph import (
    GraphNode,
    NodeStatus
)

from app.workflow.state import (
    NodeResult,
    WorkflowState
)


class RetrievalNode:

    def execute(
        self,
        state: WorkflowState,
        node: GraphNode
    ) -> NodeResult:

        return NodeResult(
            node_id=node.node_id,
            status=NodeStatus.FAILED,
            error=(
                f"{node.node_type.value} "
                "is not implemented yet"
            )
        )