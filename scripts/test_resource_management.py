import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "backend"))

from app.api.schemas.inference import (
    ExecutionConstraints,
    InferenceRequest
)
from app.core.exceptions import NeuroRouteError
from app.workflow.executor import GraphExecutor


def main():

    executor = GraphExecutor()

    requests = [
        (
            "Standard budget",
            InferenceRequest(
                prompt="What is artificial intelligence?"
            )
        ),
        (
            "Restricted budget",
            InferenceRequest(
                prompt=(
                    "Define machine learning "
                    "in one sentence."
                ),
                constraints=ExecutionConstraints(
                    max_cost_usd=0.0004,
                    max_output_tokens=512,
                    max_latency_seconds=20,
                    allow_escalation=False
                )
            )
        ),
        (
            "Complex request",
            InferenceRequest(
                prompt=(
                    "Design a distributed AI inference "
                    "architecture and explain its "
                    "latency optimization strategies."
                ),
                constraints=ExecutionConstraints(
                    max_cost_usd=0.005,
                    max_output_tokens=4096,
                    max_latency_seconds=60
                )
            )
        ),
        (
            "Zero budget",
            InferenceRequest(
                prompt="Explain machine learning.",
                constraints=ExecutionConstraints(
                    max_cost_usd=0
                )
            )
        ),
        (
            "Insufficient budget",
            InferenceRequest(
                prompt="Explain machine learning.",
                constraints=ExecutionConstraints(
                    max_cost_usd=0.000001
                )
            )
        )
    ]

    try:

        for scenario, request in requests:

            print("\n" + "=" * 70)

            print("SCENARIO:", scenario)
            print("REQUEST:", request.prompt)

            print(
                "CONSTRAINTS:",
                request.constraints.model_dump()
            )

            try:

                result = executor.execute(request)

                print("EXECUTION ID:", result.execution_id)
                print("SUCCESS:", result.success)
                print("STATUS:", result.status.value)
                print("ROUTE:", result.route)
                print("MODEL:", result.selected_model)
                print("ANSWER:", result.answer)

                if result.metrics:

                    metrics = result.metrics

                    print("\nRESOURCE METRICS:")

                    print(
                        "MAX BUDGET:",
                        metrics.max_cost_usd
                    )

                    print(
                        "ESTIMATED COST:",
                        metrics.estimated_cost_usd
                    )

                    print(
                        "ACCOUNTED COST:",
                        metrics.accounted_cost_usd
                    )

                    print(
                        "REMAINING BUDGET:",
                        metrics.remaining_budget_usd
                    )

                    print(
                        "BUDGET UTILIZATION:",
                        round(
                            metrics.budget_utilization * 100,
                            4
                        ),
                        "%"
                    )

                    print(
                        "LATENCY:",
                        round(metrics.latency_ms, 2),
                        "ms"
                    )

                    print(
                        "REMAINING TIME:",
                        round(
                            metrics.remaining_time_seconds,
                            4
                        ),
                        "seconds"
                    )

                    print(
                        "TOTAL ATTEMPTS:",
                        metrics.total_attempts
                    )

                    print(
                        "UNKNOWN ATTEMPTS:",
                        metrics.unknown_attempts
                    )

                    print(
                        "RETRIES:",
                        metrics.retry_count
                    )

                    print(
                        "ESCALATIONS:",
                        metrics.escalation_count
                    )

                    print(
                        "BUDGET EXCEEDED:",
                        metrics.budget_exceeded
                    )

                    print(
                        "DEADLINE EXCEEDED:",
                        metrics.deadline_exceeded
                    )

                    print(
                        "COST UNCERTAIN:",
                        metrics.cost_uncertain
                    )

                    print(
                        "TOKEN USAGE:",
                        metrics.token_usage
                    )

                print("\nNODE EXECUTION:")

                for node_id, node in (
                    result.node_results.items()
                ):

                    print(
                        f"{node_id}: "
                        f"{node.status.value} | "
                        f"{node.latency_ms:.2f} ms"
                    )

                print("ERRORS:", result.errors)

            except NeuroRouteError as exc:

                print("ERROR CODE:", exc.code)
                print("MESSAGE:", exc.message)

    finally:

        executor.close()

    print("\nResource management checks completed.")


if __name__ == "__main__":
    main()