from concurrent.futures import ThreadPoolExecutor
from time import perf_counter

import pytest

from app.core.exceptions import (
    BudgetExceededError,
    NeuroRouteError
)
from app.optimization.budget_manager import BudgetManager


@pytest.fixture
def budget():
    return BudgetManager(
        max_cost_usd=0.001,
        max_latency_seconds=60
    )


def test_initial_budget(budget):
    assert budget.remaining_budget == pytest.approx(0.001)
    assert budget.accounted_cost == 0
    assert budget.reserved_cost == 0


def test_reservation(budget):
    reservation = budget.reserve(
        "primary",
        "fast",
        0.0004
    )

    assert reservation.reservation_id
    assert budget.reserved_cost == pytest.approx(0.0004)
    assert budget.remaining_budget == pytest.approx(0.0006)


def test_insufficient_budget(budget):
    with pytest.raises(BudgetExceededError):
        budget.reserve(
            "primary",
            "fast",
            0.002
        )


def test_reconciliation(budget):
    reservation = budget.reserve(
        "primary",
        "fast",
        0.0004
    )

    budget.reconcile(
        reservation.reservation_id,
        actual_cost_usd=0.0002,
        token_usage=None,
        successful=True
    )

    assert budget.reserved_cost == 0
    assert budget.accounted_cost == pytest.approx(0.0002)
    assert budget.remaining_budget == pytest.approx(0.0008)


def test_release_reservation(budget):
    reservation = budget.reserve(
        "primary",
        "fast",
        0.0004
    )

    budget.release(reservation.reservation_id)

    assert budget.remaining_budget == pytest.approx(0.001)


def test_unknown_failed_attempt(budget):
    reservation = budget.reserve(
        "primary",
        "fast",
        0.0004
    )

    budget.reconcile(
        reservation.reservation_id,
        actual_cost_usd=None,
        token_usage=None,
        successful=False
    )

    snapshot = budget.snapshot()

    assert snapshot.usage_uncertain
    assert snapshot.unknown_attempts == 1
    assert snapshot.accounted_cost_usd == pytest.approx(0.0004)


def test_unknown_success_blocks_more_calls(budget):
    reservation = budget.reserve(
        "primary",
        "fast",
        0.0004
    )

    budget.reconcile(
        reservation.reservation_id,
        actual_cost_usd=None,
        token_usage=None,
        successful=True
    )

    with pytest.raises(BudgetExceededError):
        budget.reserve(
            "escalation",
            "strong",
            0.0001
        )


def test_budget_overrun(budget):
    reservation = budget.reserve(
        "primary",
        "fast",
        0.0004
    )

    budget.reconcile(
        reservation.reservation_id,
        actual_cost_usd=0.0015,
        token_usage=None,
        successful=True
    )

    assert budget.budget_exceeded
    assert budget.remaining_budget == 0

    with pytest.raises(BudgetExceededError):
        budget.reserve(
            "escalation",
            "strong",
            0.0
        )


def test_deadline_exceeded():
    budget = BudgetManager(
        max_cost_usd=0.001,
        max_latency_seconds=1,
        started_at=perf_counter() - 5
    )

    assert budget.remaining_time() == 0

    with pytest.raises(
        NeuroRouteError,
        match="deadline"
    ):
        budget.reserve(
            "primary",
            "fast",
            0.0001
        )


@pytest.mark.parametrize(
    "cost",
    [
        -1,
        float("nan"),
        float("inf")
    ]
)
def test_invalid_cost(budget, cost):
    with pytest.raises(ValueError):
        budget.reserve(
            "primary",
            "fast",
            cost
        )


def test_double_reconciliation(budget):
    reservation = budget.reserve(
        "primary",
        "fast",
        0.0004
    )

    budget.reconcile(
        reservation.reservation_id,
        actual_cost_usd=0.0002,
        token_usage=None,
        successful=True
    )

    with pytest.raises(KeyError):
        budget.reconcile(
            reservation.reservation_id,
            actual_cost_usd=0.0002,
            token_usage=None,
            successful=True
        )


def test_parallel_reservation_safety(budget):

    def reserve(index):
        try:
            budget.reserve(
                f"node-{index}",
                "fast",
                0.0006
            )

            return True

        except BudgetExceededError:
            return False

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(
            pool.map(
                reserve,
                [1, 2]
            )
        )

    assert sum(results) == 1
    assert budget.reserved_cost == pytest.approx(0.0006)


def test_budget_utilization(budget):
    reservation = budget.reserve(
        "primary",
        "fast",
        0.0005
    )

    budget.reconcile(
        reservation.reservation_id,
        actual_cost_usd=0.0005,
        token_usage=None,
        successful=True
    )

    assert (
        budget.snapshot().budget_utilization
        == pytest.approx(0.5)
    )


def test_independent_budgets(budget):
    another = BudgetManager(
        max_cost_usd=0.001,
        max_latency_seconds=60
    )

    budget.reserve(
        "primary",
        "fast",
        0.0008
    )

    assert another.remaining_budget == pytest.approx(0.001)