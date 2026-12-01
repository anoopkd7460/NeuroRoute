import sys

import httpx


BASE_URL = "http://127.0.0.1:8000"


def main():
    scenarios = [
        {
            "name": "Simple factual request",
            "payload": {
                "prompt": "What is the capital of India?"
            },
            "expected_http": 200,
            "expected_status": "SUCCESS",
            "expected_route": "FAST"
        },
        {
            "name": "Complex reasoning",
            "payload": {
                "prompt": (
                    "Design and optimize a distributed "
                    "AI inference architecture. Explain "
                    "the main components in five points."
                ),
                "constraints": {
                    "max_output_tokens": 4096,
                    "max_cost_usd": 0.005,
                    "max_latency_seconds": 60
                }
            },
            "expected_http": 200,
            "expected_status": "SUCCESS",
            "expected_route": "STRONG"
        },
        {
            "name": "Restricted budget",
            "payload": {
                "prompt": (
                    "Define machine learning "
                    "in one sentence."
                ),
                "constraints": {
                    "max_cost_usd": 0.0004,
                    "max_output_tokens": 512,
                    "max_latency_seconds": 20,
                    "allow_escalation": False
                }
            },
            "expected_http": 200,
            "expected_status": "SUCCESS",
            "expected_route": "FAST"
        },
        {
            "name": "Document retrieval unavailable",
            "payload": {
                "prompt": "Summarize this report.",
                "document_ids": [
                    "demo-document"
                ]
            },
            "expected_http": 200,
            "expected_status": "FAILED",
            "expected_route": "HYBRID_RAG"
        },
        {
            "name": "Zero budget rejection",
            "payload": {
                "prompt": "Explain machine learning.",
                "constraints": {
                    "max_cost_usd": 0
                }
            },
            "expected_http": 422,
            "expected_error": "BUDGET_EXCEEDED"
        },
        {
            "name": "Unsupported image modality",
            "payload": {
                "prompt": "Describe the uploaded image.",
                "modality": "IMAGE"
            },
            "expected_http": 400
        },
        {
            "name": "Invalid empty prompt",
            "payload": {
                "prompt": ""
            },
            "expected_http": 422
        }
    ]

    passed = 0
    failed = 0

    with httpx.Client(
        base_url=BASE_URL,
        timeout=75
    ) as client:

        try:
            health = client.get("/api/health")

            health.raise_for_status()

            print("HEALTH:", health.json())

            models = client.get("/api/models")

            models.raise_for_status()

            print(
                "REGISTERED MODELS:",
                models.json().get("count")
            )

        except httpx.HTTPError as exc:
            print("Backend connectivity failed:", exc)
            return 1

        for scenario in scenarios:

            print("\n" + "=" * 70)

            print("SCENARIO:", scenario["name"])

            try:
                response = client.post(
                    "/api/inference",
                    json=scenario["payload"]
                )

                data = response.json()

                print(
                    "HTTP STATUS:",
                    response.status_code
                )

                print(
                    "EXECUTION ID:",
                    data.get("execution_id")
                )

                print(
                    "SUCCESS:",
                    data.get("success")
                )

                print(
                    "STATUS:",
                    data.get("status")
                )

                print(
                    "ROUTE:",
                    data.get("route")
                )

                print(
                    "MODEL:",
                    data.get("selected_model")
                )

                answer = data.get("answer")

                if answer:
                    print(
                        "ANSWER:",
                        answer[:500]
                    )

                verification = data.get(
                    "verification"
                )

                if verification:
                    print(
                        "VERIFICATION:",
                        verification
                    )

                metrics = data.get("metrics")

                if metrics:
                    print("\nRESOURCE METRICS:")

                    for key, value in metrics.items():
                        print(
                            f"{key}: {value}"
                        )

                graph = data.get("graph", {})

                if graph:
                    print(
                        "\nGRAPH ID:",
                        graph.get("graph_id")
                    )

                    print(
                        "GRAPH NODES:",
                        len(graph.get("nodes", []))
                    )

                    print(
                        "GRAPH EDGES:",
                        len(graph.get("edges", []))
                    )

                node_results = data.get(
                    "node_results",
                    {}
                )

                if node_results:

                    print("\nNODE EXECUTION:")

                    for node_id, node in (
                        node_results.items()
                    ):
                        print(
                            f"{node_id}: "
                            f"{node['status']} | "
                            f"{node['latency_ms']:.2f} ms"
                        )

                if data.get("error"):
                    print(
                        "ERROR:",
                        data["error"]
                    )

                if data.get("errors"):
                    print(
                        "ERRORS:",
                        data["errors"]
                    )

                matches = (
                    response.status_code
                    == scenario["expected_http"]
                )

                if "expected_status" in scenario:
                    matches = (
                        matches
                        and data.get("status")
                        == scenario["expected_status"]
                    )

                if "expected_route" in scenario:
                    matches = (
                        matches
                        and data.get("route")
                        == scenario["expected_route"]
                    )

                if "expected_error" in scenario:
                    matches = (
                        matches
                        and data.get(
                            "error",
                            {}
                        ).get("code")
                        == scenario["expected_error"]
                    )

                if (
                    scenario.get("expected_status")
                    == "SUCCESS"
                ):
                    matches = (
                        matches
                        and data.get("success") is True
                        and bool(data.get("answer"))
                    )

                if matches:
                    passed += 1
                    print("\nVALIDATION: PASSED")

                else:
                    failed += 1
                    print("\nVALIDATION: FAILED")

            except (
                httpx.HTTPError,
                ValueError
            ) as exc:

                failed += 1

                print(
                    "REQUEST FAILED:",
                    exc
                )

    print("\n" + "=" * 70)

    print("LIVE API VALIDATION SUMMARY")

    print("TOTAL:", len(scenarios))
    print("PASSED:", passed)
    print("FAILED:", failed)

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())