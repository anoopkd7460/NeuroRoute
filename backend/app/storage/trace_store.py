from datetime import datetime, timezone
from functools import lru_cache

from sqlalchemy import (
    Boolean,
    Column,
    Float,
    Integer,
    JSON,
    MetaData,
    String,
    Table,
    create_engine,
    func,
    select
)

from sqlalchemy.dialects.sqlite import insert

from app.core.config import get_settings


class TraceStore:

    def __init__(self, database_url=None):

        self.engine = create_engine(
            database_url
            or get_settings().resolved_database_url
        )

        self.metadata = MetaData()

        self.table = Table(
            "execution_traces",
            self.metadata,

            Column(
                "execution_id",
                String,
                primary_key=True
            ),

            Column("created_at", String, nullable=False),
            Column("success", Boolean, nullable=False),
            Column("status", String, nullable=False),
            Column("route", String),
            Column("selected_model", String),
            Column("latency_ms", Float),
            Column("estimated_cost_usd", Float),
            Column("total_tokens", Integer),
            Column("retry_count", Integer, nullable=False),
            Column("escalation_count", Integer, nullable=False),
            Column("trace", JSON, nullable=False)
        )

        self.metadata.create_all(self.engine)

    def record(self, trace: dict):

        metrics = trace.get("metrics") or {}

        usage = metrics.get("token_usage") or {}

        values = {
            "execution_id": trace["execution_id"],

            "created_at": datetime.now(
                timezone.utc
            ).isoformat(),

            "success": trace["success"],
            "status": trace["status"],
            "route": trace.get("route"),
            "selected_model": trace.get("selected_model"),
            "latency_ms": metrics.get("latency_ms"),

            "estimated_cost_usd": metrics.get(
                "estimated_cost_usd"
            ),

            "total_tokens": usage.get("total_tokens"),

            "retry_count": metrics.get(
                "retry_count", 0
            ),

            "escalation_count": metrics.get(
                "escalation_count", 0
            ),

            "trace": trace
        }

        statement = (
            insert(self.table)
            .values(**values)
            .on_conflict_do_nothing(
                index_elements=["execution_id"]
            )
        )

        with self.engine.begin() as connection:

            connection.execute(statement)

    def list_executions(
        self,
        limit: int = 20
    ) -> list[dict]:

        columns = [
            column
            for column in self.table.c
            if column.name != "trace"
        ]

        statement = (
            select(*columns)

            .order_by(
                self.table.c.created_at.desc(),
                self.table.c.execution_id.desc()
            )

            .limit(limit)
        )

        with self.engine.connect() as connection:

            rows = connection.execute(
                statement
            ).mappings().all()

        return [dict(row) for row in rows]

    def get_execution(
        self,
        execution_id: str
    ) -> dict | None:

        statement = (
            select(
                self.table.c.trace,
                self.table.c.created_at
            )

            .where(
                self.table.c.execution_id
                == execution_id
            )
        )

        with self.engine.connect() as connection:

            row = connection.execute(
                statement
            ).mappings().first()

        if row is None:
            return None

        return {
            **row["trace"],
            "created_at": row["created_at"]
        }

    def summary(self) -> dict:

        table = self.table

        statement = select(

            func.count(
                table.c.execution_id
            ).label("total_executions"),

            func.coalesce(
                func.sum(
                    table.c.success.cast(Integer)
                ), 0
            ).label("successful_executions"),

            func.avg(
                table.c.latency_ms
            ).label("average_latency_ms"),

            func.avg(
                table.c.estimated_cost_usd
            ).label("average_cost_usd"),

            func.coalesce(
                func.sum(
                    table.c.estimated_cost_usd
                ), 0
            ).label("total_estimated_cost_usd"),

            func.count(
                table.c.estimated_cost_usd
            ).label("known_cost_executions"),

            func.coalesce(
                func.sum(table.c.total_tokens), 0
            ).label("total_known_tokens"),

            func.count(
                table.c.total_tokens
            ).label("known_token_executions"),

            func.coalesce(
                func.sum(table.c.retry_count), 0
            ).label("total_retries"),

            func.coalesce(
                func.sum(table.c.escalation_count), 0
            ).label("total_escalations")
        )

        with self.engine.connect() as connection:

            result = dict(
                connection.execute(
                    statement
                ).mappings().one()
            )

            routes = connection.execute(
                select(
                    table.c.route,

                    func.count(
                        table.c.execution_id
                    ).label("count")
                )
                .group_by(table.c.route)
            ).mappings().all()

            models = connection.execute(
                select(
                    table.c.selected_model,

                    func.count(
                        table.c.execution_id
                    ).label("count")
                )
                .group_by(table.c.selected_model)
            ).mappings().all()

        total = result["total_executions"]

        successful = result["successful_executions"]

        result["failed_executions"] = (
            total - successful
        )

        result["success_rate"] = (
            successful / total
            if total > 0
            else 0.0
        )

        result["unknown_cost_executions"] = (
            total - result["known_cost_executions"]
        )

        result["unknown_token_executions"] = (
            total - result["known_token_executions"]
        )

        result["route_distribution"] = [
            dict(row) for row in routes
        ]

        result["model_distribution"] = [
            dict(row) for row in models
        ]

        return result

    def close(self):

        self.engine.dispose()


@lru_cache
def get_trace_store() -> TraceStore:

    return TraceStore()