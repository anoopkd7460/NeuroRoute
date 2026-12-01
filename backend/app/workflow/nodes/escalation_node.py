from app.api.schemas.graph import (
    GraphNode,
    NodeStatus
)

from app.workflow.nodes.model_node import (
    ModelNode
)

from app.workflow.state import (
    NodeResult,
    WorkflowState
)


class EscalationNode:

    def __init__(
        self,
        model_node: ModelNode
    ):

        self.model_node = model_node

    def execute(
        self,
        state: WorkflowState,
        node: GraphNode
    ) -> NodeResult:

        constraints = (
            state["request"].constraints
        )

        verification = (
            state["results"].get(
                "verification"
            )
        )

        if not constraints.allow_escalation:

            return NodeResult(
                node_id=node.node_id,
                status=NodeStatus.SKIPPED,
                error="Escalation disabled"
            )

        if (
            verification is None
            or verification.verification is None
        ):

            return NodeResult(
                node_id=node.node_id,
                status=NodeStatus.FAILED,
                error=(
                    "Previous verification "
                    "result unavailable"
                )
            )

        if verification.verification.passed:

            return NodeResult(
                node_id=node.node_id,
                status=NodeStatus.SKIPPED
            )

        return self.model_node.execute(
            state=state,
            node=node,
            escalation=True
        )