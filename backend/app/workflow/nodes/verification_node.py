from app.api.schemas.graph import (
    GraphNode,
    NodeStatus
)

from app.api.schemas.inference import (
    RiskLevel,
    VerificationResult
)

from app.workflow.state import (
    NodeResult,
    WorkflowState
)


class VerificationNode:

    def execute(
        self,
        state: WorkflowState,
        node: GraphNode
    ) -> NodeResult:

        source_id = node.dependencies[0]

        candidate = state["results"].get(
            source_id
        )

        reasons = []

        score = 0.0

        if candidate is None:

            reasons.append(
                "Model result is missing"
            )

        elif candidate.status != NodeStatus.SUCCESS:

            reasons.append(
                "Model execution did not succeed"
            )

        elif not candidate.content:

            reasons.append(
                "Model returned no answer"
            )

        else:

            score = 0.60

            reasons.append(
                "Non-empty answer received"
            )

            if candidate.finish_reason == "stop":

                score += 0.30

                reasons.append(
                    "Model completed normally"
                )

            else:

                reasons.append(
                    "Model response may be incomplete"
                )

        mode = node.configuration.get(
            "mode",
            "STANDARD"
        )

        threshold = float(
            node.configuration.get(
                "threshold",
                0.75
            )
        )

        passed = (
            score >= threshold
            and candidate is not None
            and candidate.status == NodeStatus.SUCCESS
            and bool(candidate.content)
        )

        if mode == "EVIDENCE":

            passed = False

            reasons.append(
                "Evidence grounding is not implemented"
            )

        if state["analysis"].risk_level == RiskLevel.HIGH:

            passed = False

            reasons.append(
                "High-risk semantic verification "
                "is not available yet"
            )

        reasons.append(
            "Preliminary structural check only; "
            "factual accuracy has not been established"
        )

        return NodeResult(
            node_id=node.node_id,
            status=NodeStatus.SUCCESS,
            verification=VerificationResult(
                passed=passed,
                confidence_score=round(score, 4),
                reasons=reasons,
                escalation_required=not passed
            )
        )