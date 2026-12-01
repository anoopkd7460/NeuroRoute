from dataclasses import dataclass

from app.core.config import get_settings

from app.intelligence.request_analyzer import (
    RequestAnalysis
)

from app.models.capabilities import ModelSpec

from app.storage.performance_store import (
    PerformanceStore
)


@dataclass(frozen=True)
class AdaptiveDecision:

    model_id: str
    score: float
    observations: int


class AdaptivePolicy:

    def __init__(
        self,
        store: PerformanceStore,
        settings=None
    ):

        self.store = store

        self.settings = (
            settings or get_settings()
        )

    @staticmethod
    def efficiency(
        best: float,
        actual: float
    ) -> float:

        if actual == 0:
            return 1.0

        return max(
            0.0,
            min(1.0, best / actual)
        )

    def choose(
        self,
        analysis: RequestAnalysis,
        candidates: list[ModelSpec],
        baseline_model: ModelSpec
    ) -> AdaptiveDecision | None:

        if len(candidates) < 2:
            return None

        history = self.store.get_performance(
            task_category=analysis.task_category.value,
            complexity=analysis.complexity.value,
            risk_level=analysis.risk_level.value
        )

        minimum = (
            self.settings.MIN_OPTIMIZATION_OBSERVATIONS
        )

        if any(
            model.model_id not in history
            or history[
                model.model_id
            ].observations < minimum

            for model in candidates
        ):
            return None

        performance = [
            history[model.model_id]
            for model in candidates
        ]

        minimum_cost = min(
            item.average_cost_usd
            for item in performance
        )

        minimum_latency = min(
            item.average_latency_ms
            for item in performance
        )

        decisions = []

        for item in performance:

            cost_score = self.efficiency(
                minimum_cost,
                item.average_cost_usd
            )

            latency_score = self.efficiency(
                minimum_latency,
                item.average_latency_ms
            )

            score = (
                self.settings.QUALITY_WEIGHT
                * item.quality

                + self.settings.RELIABILITY_WEIGHT
                * item.reliability

                + self.settings.COST_WEIGHT
                * cost_score

                + self.settings.LATENCY_WEIGHT
                * latency_score
            )

            decisions.append(
                AdaptiveDecision(
                    model_id=item.model_id,
                    score=round(score, 6),
                    observations=item.observations
                )
            )

        return max(
            decisions,

            key=lambda item: (
                item.score,
                item.model_id == baseline_model.model_id
            )
        )