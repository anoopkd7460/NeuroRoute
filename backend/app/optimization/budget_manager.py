from math import isfinite
from threading import RLock
from time import perf_counter
from uuid import uuid4

from pydantic import BaseModel

from app.api.schemas.inference import TokenUsage

from app.core.exceptions import (
    BudgetExceededError,
    NeuroRouteError
)


class BudgetSnapshot(BaseModel):

    max_cost_usd: float

    accounted_cost_usd: float

    reserved_cost_usd: float

    remaining_budget_usd: float

    budget_utilization: float

    remaining_time_seconds: float

    budget_exceeded: bool

    deadline_exceeded: bool

    usage_uncertain: bool

    unknown_attempts: int

    total_attempts: int


class BudgetReservation(BaseModel):

    reservation_id: str

    node_id: str

    model_id: str

    estimated_cost_usd: float


class AttemptRecord(BaseModel):

    reservation_id: str

    node_id: str

    model_id: str

    estimated_cost_usd: float

    token_usage: TokenUsage | None = None

    successful: bool

    cost_uncertain: bool


class BudgetManager:

    def __init__(
        self,
        max_cost_usd: float,
        max_latency_seconds: float,
        started_at: float | None = None
    ):

        if (
            not isfinite(max_cost_usd)
            or max_cost_usd < 0
        ):
            raise ValueError("Invalid cost budget")

        if (
            not isfinite(max_latency_seconds)
            or max_latency_seconds <= 0
        ):
            raise ValueError("Invalid latency budget")

        self.max_cost_usd = max_cost_usd

        self.started_at = (
            perf_counter()
            if started_at is None
            else started_at
        )

        self.deadline = (
            self.started_at + max_latency_seconds
        )

        self._reservations = {}

        self._records = []

        self._blocked_for_unknown_usage = False

        self._lock = RLock()

    @staticmethod
    def validate_cost(cost: float):

        if not isfinite(cost) or cost < 0:

            raise ValueError(
                "Cost must be finite and non-negative"
            )

    @property
    def accounted_cost(self) -> float:

        with self._lock:

            return sum(
                record.estimated_cost_usd
                for record in self._records
            )

    @property
    def reserved_cost(self) -> float:

        with self._lock:

            return sum(
                reservation.estimated_cost_usd
                for reservation
                in self._reservations.values()
            )

    @property
    def remaining_budget(self) -> float:

        with self._lock:

            return max(
                0.0,
                self.max_cost_usd
                - self.accounted_cost
                - self.reserved_cost
            )

    @property
    def budget_exceeded(self) -> bool:

        with self._lock:

            return (
                self.accounted_cost
                + self.reserved_cost
                > self.max_cost_usd + 1e-12
            )

    def remaining_time(self) -> float:

        return max(
            0.0,
            self.deadline - perf_counter()
        )

    def ensure_time_available(self):

        if self.remaining_time() <= 0:

            raise NeuroRouteError(
                message="Execution deadline exceeded",
                code="DEADLINE_EXCEEDED",
                status_code=408
            )

    def reserve(
        self,
        node_id: str,
        model_id: str,
        estimated_cost_usd: float
    ) -> BudgetReservation:

        self.validate_cost(
            estimated_cost_usd
        )

        with self._lock:

            self.ensure_time_available()

            if self._blocked_for_unknown_usage:

                raise BudgetExceededError(
                    "Previous successful invocation "
                    "has unknown usage; additional "
                    "inference blocked"
                )

            if (
                estimated_cost_usd
                > self.remaining_budget + 1e-12
                or self.budget_exceeded
            ):

                raise BudgetExceededError(
                    "Insufficient remaining "
                    "inference budget"
                )

            reservation = BudgetReservation(
                reservation_id=str(uuid4()),
                node_id=node_id,
                model_id=model_id,
                estimated_cost_usd=estimated_cost_usd
            )

            self._reservations[
                reservation.reservation_id
            ] = reservation

            return reservation.model_copy(
                deep=True
            )

    def reconcile(
        self,
        reservation_id: str,
        actual_cost_usd: float | None,
        token_usage: TokenUsage | None,
        successful: bool
    ) -> AttemptRecord:

        if actual_cost_usd is not None:

            self.validate_cost(
                actual_cost_usd
            )

        with self._lock:

            if reservation_id not in (
                self._reservations
            ):

                raise KeyError(
                    "Unknown or settled reservation"
                )

            reservation = self._reservations.pop(
                reservation_id
            )

            uncertain = (
                actual_cost_usd is None
            )

            if uncertain and successful:

                self._blocked_for_unknown_usage = True

            accounted_cost = (
                reservation.estimated_cost_usd
                if uncertain
                else actual_cost_usd
            )

            record = AttemptRecord(
                reservation_id=reservation_id,
                node_id=reservation.node_id,
                model_id=reservation.model_id,
                estimated_cost_usd=accounted_cost,
                token_usage=token_usage,
                successful=successful,
                cost_uncertain=uncertain
            )

            self._records.append(
                record.model_copy(deep=True)
            )

            return record

    def release(
        self,
        reservation_id: str
    ):

        with self._lock:

            if reservation_id not in (
                self._reservations
            ):

                raise KeyError(
                    "Unknown or settled reservation"
                )

            del self._reservations[
                reservation_id
            ]

    def records(self) -> list[AttemptRecord]:

        with self._lock:

            return [
                record.model_copy(deep=True)
                for record in self._records
            ]

    def snapshot(self) -> BudgetSnapshot:

        with self._lock:

            accounted = self.accounted_cost

            reserved = self.reserved_cost

            remaining_time = self.remaining_time()

            utilization = (
                (accounted + reserved)
                / self.max_cost_usd
                if self.max_cost_usd > 0
                else 0.0
            )

            unknown_attempts = sum(
                record.cost_uncertain
                for record in self._records
            )

            return BudgetSnapshot(
                max_cost_usd=self.max_cost_usd,
                accounted_cost_usd=accounted,
                reserved_cost_usd=reserved,
                remaining_budget_usd=(
                    self.remaining_budget
                ),
                budget_utilization=utilization,
                remaining_time_seconds=remaining_time,
                budget_exceeded=self.budget_exceeded,
                deadline_exceeded=remaining_time <= 0,
                usage_uncertain=unknown_attempts > 0,
                unknown_attempts=unknown_attempts,
                total_attempts=len(self._records)
            )