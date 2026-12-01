import sys
from pathlib import Path

import httpx
import unicodedata

ROOT = Path(__file__).resolve().parents[1]

BASE_URL = "http://127.0.0.1:8000"

DOCUMENT = (
    ROOT
    / "data"
    / "samples"
    / "neuroroute_sample_report.txt"
)


def main():

    print("Starting NeuroRoute RAG validation...")

    if not DOCUMENT.exists():
        print("ERROR: Sample document not found")
        return 1

    if DOCUMENT.stat().st_size == 0:
        print("ERROR: Sample document is empty")
        return 1

    passed = 0
    failed = 0

    with httpx.Client(
        base_url=BASE_URL,
        timeout=180
    ) as client:

        try:
            health = client.get("/api/health")
            health.raise_for_status()

            print("HEALTH:", health.json())

        except httpx.HTTPError as exc:
            print("Backend connectivity failed:", exc)
            return 1

        print("\nUPLOADING DOCUMENT")

        with DOCUMENT.open("rb") as file:

            response = client.post(
                "/api/documents",
                files={
                    "file": (
                        DOCUMENT.name,
                        file,
                        "text/plain"
                    )
                }
            )

        print(
            "UPLOAD HTTP STATUS:",
            response.status_code
        )

        if response.status_code != 200:
            print(response.text)
            return 1

        upload = response.json()
        document = upload["document"]
        document_id = document["document_id"]

        print("DOCUMENT ID:", document_id)
        print("FILENAME:", document["filename"])
        print("PAGES:", document["page_count"])
        print("CHUNKS:", document["chunk_count"])
        print("DUPLICATE:", upload["duplicate"])

        scenarios = [
            (
                "Revenue retrieval",
                "What was the total Q4 revenue?",
                ["12 million", "12,000,000"]
            ),
            (
                "Operating profit retrieval",
                "What was the Q4 operating profit?",
                ["4 million", "4,000,000"]
            ),
            (
                "Customer retention retrieval",
                "What was the customer retention rate?",
                ["91%", "91 percent"]
            ),
            (
                "Regional performance",
                "Which region generated the highest revenue?",
                ["north"]
            ),
            (
                "Operational performance",
                "What was the new average order processing time?",
                ["30 hours"]
            )
        ]

        for name, prompt, expected in scenarios:

            print("\n" + "=" * 70)
            print("SCENARIO:", name)
            print("QUESTION:", prompt)

            try:

                response = client.post(
                    "/api/inference",
                    json={
                        "prompt": prompt,
                        "document_ids": [
                            document_id
                        ],
                        "constraints": {
                            "max_cost_usd": 0.01,
                            "max_output_tokens": 2048,
                            "max_latency_seconds": 60,
                            "allow_escalation": True
                        }
                    }
                )

                data = response.json()

                answer = data.get("answer") or ""

                print(
                    "HTTP STATUS:",
                    response.status_code
                )

                print("SUCCESS:", data.get("success"))
                print("STATUS:", data.get("status"))
                print("ROUTE:", data.get("route"))
                print("MODEL:", data.get("selected_model"))
                print("ANSWER:", answer)

                print(
                    "VERIFICATION:",
                    data.get("verification")
                )

                print(
                    "METRICS:",
                    data.get("metrics")
                )

                print("\nSOURCES:")

                sources = data.get("sources", [])

                for source in sources:

                    print(
                        source["source_id"],
                        source["filename"],
                        "Page:",
                        source["page_number"],
                        "Cited:",
                        source["cited"]
                    )

                    print(source["text"][:200])

                print("\nNODE EXECUTION:")

                for node_id, node in data.get(
                    "node_results",
                    {}
                ).items():

                    print(
                        f"{node_id}: "
                        f"{node['status']} | "
                        f"{node['latency_ms']:.2f} ms"
                    )

                    normalized_answer = " ".join(
                    unicodedata.normalize(
                        "NFKC",
                        answer
                    ).casefold().split()
                )

                answer_matches = any(
                    " ".join(
                        unicodedata.normalize(
                            "NFKC",
                            value
                        ).casefold().split()
                    ) in normalized_answer
                    for value in expected
                )

                source_matches = (
                    bool(sources)
                    and any(
                        source["cited"]
                        for source in sources
                    )
                    and all(
                        source["document_id"]
                        == document_id
                        for source in sources
                    )
                )

                valid = (
                    response.status_code == 200
                    and data.get("success") is True
                    and data.get("route") == "HYBRID_RAG"
                    and answer_matches
                    and source_matches
                )

                if valid:
                    passed += 1
                    print("\nVALIDATION: PASSED")

                else:
                    failed += 1
                    print("\nVALIDATION: FAILED")

                    print(
                        "ERRORS:",
                        data.get(
                            "errors",
                            data.get("error")
                        )
                    )

            except (
                httpx.HTTPError,
                ValueError
            ) as exc:

                failed += 1
                print("REQUEST FAILED:", exc)

        print("\n" + "=" * 70)
        print("DOCUMENT RAG VALIDATION SUMMARY")
        print("TOTAL:", len(scenarios))
        print("PASSED:", passed)
        print("FAILED:", failed)

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())