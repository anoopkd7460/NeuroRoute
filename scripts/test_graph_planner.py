import sys

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(ROOT / "backend")
)

from app.api.schemas.inference import (
    ExecutionConstraints,
    InferenceRequest,
    Modality
)

from app.core.exceptions import (
    NeuroRouteError
)

from app.planner.graph_planner import (
    get_graph_planner
)

from app.planner.graph_validator import (
    GraphValidator
)


def main():

    planner = get_graph_planner()

    validator = GraphValidator()

    requests = [

        InferenceRequest(
            prompt="What is the capital of India?"
        ),

        InferenceRequest(
            prompt="Explain machine learning."
        ),

        InferenceRequest(
            prompt=(
                "Design a distributed system "
                "architecture and optimize its latency."
            )
        ),

        InferenceRequest(
            prompt="Summarize this uploaded report.",
            document_ids=["demo-document"]
        ),

        InferenceRequest(
            prompt="Give me investment advice."
        ),

        InferenceRequest(
            prompt="Explain artificial intelligence.",
            constraints=ExecutionConstraints(
                allow_escalation=False
            )
        ),

        InferenceRequest(
            prompt="Explain machine learning.",
            constraints=ExecutionConstraints(
                max_cost_usd=0
            )
        ),

        InferenceRequest(
            prompt="Describe the uploaded image.",
            modality=Modality.IMAGE
        )
    ]

    for request in requests:

        print("\n" + "=" * 70)

        print("REQUEST:", request.prompt)

        try:

            graph = planner.plan(request)

            validation = validator.validate(
                graph
            )

            print("GRAPH ID:", graph.graph_id)

            print("ROUTE:", graph.route)

            print("MODEL:", graph.selected_model)

            print(
                "ESCALATION MODEL:",
                graph.escalation_model
            )

            print("REASON:", graph.routing_reason)

            print(
                "ESTIMATED COST:",
                f"${graph.estimated_cost:.8f}"
            )

            print(
                "MAX PATH ESTIMATED COST:",
                f"${graph.estimated_max_path_cost:.8f}"
            )

            print(
                "PLANNING LATENCY:",
                round(
                    graph.planning_latency_ms,
                    4
                ),
                "ms"
            )

            print("DAG VALID:", validation.valid)

            print(
                "TOTAL NODES:",
                len(graph.nodes)
            )

            print(
                "TOTAL EDGES:",
                len(graph.edges)
            )

            print("\nNODES:")

            for node in graph.nodes:

                print(
                    f"  {node.node_id}: "
                    f"{node.node_type.value}"
                )

            print("\nEDGES:")

            for edge in graph.edges:

                print(
                    f"  {edge.source} -> "
                    f"{edge.target} "
                    f"[{edge.condition.value}]"
                )

            print(
                "\nTOPOLOGICAL ORDER:",
                validation.topological_order
            )

        except NeuroRouteError as exc:

            print("ERROR CODE:", exc.code)

            print("MESSAGE:", exc.message)

    print("\nGraph planner checks completed.")


if __name__ == "__main__":
    main()