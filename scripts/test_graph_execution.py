import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(ROOT / "backend")
)

from app.api.schemas.inference import (
    InferenceRequest,
    ExecutionConstraints
)

from app.core.exceptions import NeuroRouteError

from app.workflow.executor import GraphExecutor


def main():

    executor = GraphExecutor()

    requests = [

        InferenceRequest(
            prompt="What is the capital of India?"
        ),

        InferenceRequest(
            prompt="Explain machine learning."
        ),

        InferenceRequest(
            prompt=(
                "Design a distributed inference "
                "architecture and explain how to "
                "optimize its latency."
            ),
            constraints=ExecutionConstraints(
                max_output_tokens=4096,
            )
        ),

        InferenceRequest(
            prompt="What is artificial intelligence?",
            constraints=ExecutionConstraints(
                allow_escalation=False
            )
        ),

        InferenceRequest(
            prompt="Summarize this report.",
            document_ids=["demo-document"]
        ),

        InferenceRequest(
            prompt="Explain machine learning.",
            constraints=ExecutionConstraints(
                max_cost_usd=0
            )
        )
    ]

    try:

        for request in requests:

            print("\n" + "=" * 70)

            print("REQUEST:", request.prompt)

            try:

                result = executor.execute(
                    request
                )

                print(
                    "EXECUTION ID:",
                    result.execution_id
                )

                print(
                    "SUCCESS:",
                    result.success
                )

                print(
                    "STATUS:",
                    result.status.value
                )

                print("ROUTE:", result.route)

                print(
                    "MODEL:",
                    result.selected_model
                )

                print("ANSWER:", result.answer)

                if result.verification:

                    print(
                        "VERIFICATION:",
                        result.verification.model_dump()
                    )

                if result.metrics:

                    print(
                        "METRICS:",
                        result.metrics.model_dump()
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

                print(
                    "COMPLETED:",
                    result.completed_nodes
                )

                print(
                    "FAILED:",
                    result.failed_nodes
                )

                print(
                    "SKIPPED:",
                    result.skipped_nodes
                )

                print(
                    "ERRORS:",
                    result.errors
                )

            except NeuroRouteError as exc:

                print(
                    "ERROR CODE:",
                    exc.code
                )

                print(
                    "MESSAGE:",
                    exc.message
                )

    finally:

        executor.close()

    print("\nGraph execution checks completed.")


if __name__ == "__main__":
    main()