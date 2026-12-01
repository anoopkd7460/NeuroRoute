from dataclasses import dataclass
from datetime import datetime, timezone
from functools import lru_cache
from math import isfinite

from sqlalchemy import (
    Boolean,
    Column,
    Float,
    Integer,
    MetaData,
    String,
    Table,
    UniqueConstraint,
    create_engine,
    func,
    select
)

from sqlalchemy.dialects.sqlite import insert

from app.core.config import get_settings


@dataclass(frozen=True)
class PerformanceObservation:

    execution_id: str
    node_id: str
    task_category: str
    complexity: str
    risk_level: str
    model_id: str
    quality: float
    reliable: bool
    cost_usd: float
    latency_ms: float
    verification_type: str
    cost_uncertain: bool = False


@dataclass(frozen=True)
class ModelPerformance:

    model_id: str
    observations: int
    quality: float
    reliability: float
    average_cost_usd: float
    average_latency_ms: float


class PerformanceStore:

    def __init__(self, database_url=None):

        self.engine = create_engine(
            database_url
            or get_settings().resolved_database_url
        )

        self.metadata = MetaData()

        self.table = Table(
            "model_performance",
            self.metadata,

            Column(
                "id",
                Integer,
                primary_key=True
            ),

            Column("execution_id", String, nullable=False),
            Column("node_id", String, nullable=False),
            Column("task_category", String, nullable=False),
            Column("complexity", String, nullable=False),
            Column("risk_level", String, nullable=False),
            Column("model_id", String, nullable=False),
            Column("quality", Float, nullable=False),
            Column("reliable", Boolean, nullable=False),
            Column("cost_usd", Float, nullable=False),
            Column("latency_ms", Float, nullable=False),
            Column("verification_type", String, nullable=False),
            Column("cost_uncertain", Boolean, nullable=False),
            Column("created_at", String, nullable=False),

            UniqueConstraint(
                "execution_id",
                "node_id"
            )
        )

        self.metadata.create_all(self.engine)

    def record(self, observation: PerformanceObservation):

        if not (
            isfinite(observation.quality)
            and 0 <= observation.quality <= 1
        ):
            raise ValueError("Invalid quality score")

        if not (
            isfinite(observation.cost_usd)
            and observation.cost_usd >= 0
        ):
            raise ValueError("Invalid observation cost")

        if not (
            isfinite(observation.latency_ms)
            and observation.latency_ms >= 0
        ):
            raise ValueError("Invalid observation latency")

        values = {
            **vars(observation),

            "created_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

        statement = (
            insert(self.table)
            .values(**values)
            .on_conflict_do_nothing(
                index_elements=[
                    "execution_id",
                    "node_id"
                ]
            )
        )

        with self.engine.begin() as connection:
            connection.execute(statement)

    def get_performance(
        self,
        task_category: str,
        complexity: str,
        risk_level: str
    ) -> dict[str, ModelPerformance]:

        table = self.table

        statement = (
            select(
                table.c.model_id,

                func.count(
                    table.c.id
                ).label("observations"),

                func.avg(
                    table.c.quality
                ).label("quality"),

                func.avg(
                    table.c.reliable.cast(Integer)
                ).label("reliability"),

                func.avg(
                    table.c.cost_usd
                ).label("average_cost_usd"),

                func.avg(
                    table.c.latency_ms
                ).label("average_latency_ms")
            )

            .where(
                table.c.task_category == task_category,
                table.c.complexity == complexity,
                table.c.risk_level == risk_level
            )

            .group_by(table.c.model_id)
        )

        with self.engine.connect() as connection:

            rows = connection.execute(
                statement
            ).mappings().all()

        return {
            row["model_id"]: ModelPerformance(
                model_id=row["model_id"],
                observations=row["observations"],
                quality=float(row["quality"]),
                reliability=float(row["reliability"]),
                average_cost_usd=float(
                    row["average_cost_usd"]
                ),
                average_latency_ms=float(
                    row["average_latency_ms"]
                )
            )
            for row in rows
        }

    def close(self):

        self.engine.dispose()


@lru_cache
def get_performance_store() -> PerformanceStore:

    return PerformanceStore()