import re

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

    def __init__(self, semantic_verifier=None):

        self.semantic_verifier = semantic_verifier


    def execute(
        self,
        state: WorkflowState,
        node: GraphNode
    ) -> NodeResult:

        candidate = state["results"].get(
            node.dependencies[0]
        )

        threshold = float(
            node.configuration.get(
                "threshold",
                0.75
            )
        )

        reasons = []

        score = 0.0

        if (
            candidate is None
            or candidate.status
            != NodeStatus.SUCCESS
            or not candidate.content
            or not candidate.content.strip()
        ):

            reasons.append(
                "No usable model answer"
            )

        else:

            score += 0.60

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

        passed = score >= threshold

        if state["analysis"].retrieval_required:

            fusion = state["results"].get(
                "retrieval_fusion"
            )

            hits = (
                fusion.retrieval_hits
                if fusion is not None
                else []
            )

            answer = (
                candidate.content
                if candidate and candidate.content
                else ""
            )

            references = set(
                re.findall(
                    r"\[S(\d+)\]",
                    answer
                )
            )

            allowed = {
                str(index)
                for index in range(
                    1,
                    len(hits) + 1
                )
            }

            if not hits:

                passed = False

                score = min(
                    score,
                    0.40
                )

                reasons.append(
                    "No retrieved document evidence"
                )

            elif not references:

                passed = False

                score = min(
                    score,
                    0.60
                )

                reasons.append(
                    "Answer contains no source citations"
                )

            elif not references.issubset(
                allowed
            ):

                passed = False

                score = min(
                    score,
                    0.60
                )

                reasons.append(
                    "Answer references unknown sources"
                )

            else:

                reasons.append(
                    "All recognized source citations "
                    "reference retrieved document chunks"
                )

            reasons.append(
                "Citation structure checked; "
                "semantic claim support has not "
                "been established"
            )

        else:

            reasons.append(
                "Preliminary structural check only; "
                "factual accuracy has not been established"
            )

        if (
            passed
            and self.semantic_verifier is not None
            and self.semantic_verifier.requires_semantic_verification(
                state
            )
        ):

            semantic = self.semantic_verifier.verify(
                state,
                node,
                candidate.content
            )

            passed = semantic.passed
            score = semantic.confidence_score

            reasons.extend(semantic.reasons)

        if (
            state["analysis"].risk_level
            == RiskLevel.HIGH
        ):

            passed = False

            score = min(
                score,
                0.60
            )

            reasons.append(
                "High-risk request requires "
                "semantic verification"
            )

        verification = VerificationResult(
            passed=passed,
            confidence_score=round(
                score,
                4
            ),
            reasons=reasons,
            escalation_required=not passed
        )

        return NodeResult(
            node_id=node.node_id,
            status=NodeStatus.SUCCESS,
            verification=verification
        )