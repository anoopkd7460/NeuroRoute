import pytest

from app.api.schemas.inference import TokenUsage
from app.optimization.budget_manager import BudgetManager
from app.optimization.metrics import MetricsCollector


@pytest.fixture
def budget():
    return BudgetManager(
        max_cost_usd=0.01,
        max_latency_seconds=60
    )


def record_attempt(
    budget,
    node_id="primary_inference",
    model_id="test-fast",
    actual_cost=0.0001,
    successful=True
):
    reservation = budget.reserve(
        node_id,
        model_id,
        0.0005
    )

    budget.reconcile(
        reservation.reservation_id,
        actual_cost_usd=actual_cost,
        token_usage=(
            TokenUsage(
                input_tokens=20,
                output_tokens=30,
                total_tokens=50
            )
            if actual_cost is not None
            else None
        ),
        successful=successful
    )


def test_empty_metrics(budget):
    metrics = MetricsCollector().collect(budget)

    assert metrics.total_attempts == 0
    assert metrics.estimated_cost_usd == 0
    assert metrics.token_usage is None


def test_usage_aggregation(budget):
    record_attempt(budget)

    record_attempt(
        budget,
        node_id="escalation",
        model_id="test-strong"
    )

    metrics = MetricsCollector().collect(budget)

    assert metrics.token_usage.total_tokens == 100
    assert metrics.total_attempts == 2
    assert metrics.escalation_count == 1


def test_retry_count(budget):
    record_attempt(
        budget,
        actual_cost=None,
        successful=False
    )

    record_attempt(budget)

    metrics = MetricsCollector().collect(budget)

    assert metrics.retry_count == 1
    assert metrics.total_attempts == 2
    assert metrics.cost_uncertain
    assert metrics.estimated_cost_usd is None
    assert metrics.accounted_cost_usd == pytest.approx(0.0006)


def test_budget_metrics(budget):
    record_attempt(
        budget,
        actual_cost=0.002
    )

    metrics = MetricsCollector().collect(budget)

    assert metrics.remaining_budget_usd == pytest.approx(0.008)
    assert metrics.budget_utilization == pytest.approx(0.2)


def test_latency_metrics(budget):
    metrics = MetricsCollector().collect(budget)

    assert metrics.latency_ms >= 0
    assert metrics.remaining_time_seconds <= 60
    assert not metrics.deadline_exceeded


def test_missing_usage(budget):
    record_attempt(
        budget,
        actual_cost=None,
        successful=True
    )

    metrics = MetricsCollector().collect(budget)

    assert metrics.cost_uncertain
    assert metrics.token_usage is None
    assert metrics.estimated_cost_usd is None
    assert metrics.unknown_attempts == 1