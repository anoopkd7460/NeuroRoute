from collections import Counter
from time import perf_counter

from app.api.schemas.inference import (
    ExecutionMetrics,
    TokenUsage
)

from app.optimization.budget_manager import (
    BudgetManager
)


class MetricsCollector:

    def collect(
        self,
        budget: BudgetManager
    ) -> ExecutionMetrics:

        snapshot = budget.snapshot()

        records = budget.records()

        usage_complete = (
            bool(records)
            and all(
                record.token_usage is not None
                for record in records
            )
        )

        usage = None

        if usage_complete:

            usage = TokenUsage(
                input_tokens=sum(
                    record.token_usage.input_tokens
                    for record in records
                ),
                output_tokens=sum(
                    record.token_usage.output_tokens
                    for record in records
                ),
                total_tokens=sum(
                    record.token_usage.total_tokens
                    for record in records
                )
            )

        attempts_by_node = Counter(
            record.node_id
            for record in records
        )

        retry_count = sum(
            max(0, count - 1)
            for count in attempts_by_node.values()
        )

        escalation_count = int(
            attempts_by_node.get(
                "escalation",
                0
            ) > 0
        )

        estimated_cost = (
            None
            if snapshot.usage_uncertain
            else snapshot.accounted_cost_usd
        )

        return ExecutionMetrics(
            latency_ms=max(
                0.0,
                (
                    perf_counter()
                    - budget.started_at
                ) * 1000
            ),

            estimated_cost_usd=estimated_cost,

            token_usage=usage,

            retry_count=retry_count,

            escalation_count=escalation_count,

            max_cost_usd=snapshot.max_cost_usd,

            accounted_cost_usd=(
                snapshot.accounted_cost_usd
            ),

            remaining_budget_usd=(
                snapshot.remaining_budget_usd
            ),

            budget_utilization=(
                snapshot.budget_utilization
            ),

            max_latency_seconds=(
                budget.deadline
                - budget.started_at
            ),

            remaining_time_seconds=(
                snapshot.remaining_time_seconds
            ),

            total_attempts=(
                snapshot.total_attempts
            ),

            unknown_attempts=(
                snapshot.unknown_attempts
            ),

            cost_uncertain=(
                snapshot.usage_uncertain
            ),

            budget_exceeded=(
                snapshot.budget_exceeded
            ),

            deadline_exceeded=(
                snapshot.deadline_exceeded
            )
        )