import sys

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(ROOT / "backend")
)

from app.api.schemas.inference import (
    InferenceRequest,
    Modality
)

from app.intelligence.request_analyzer import (
    get_request_analyzer
)


def main():

    analyzer = get_request_analyzer()

    requests = [

        InferenceRequest(
            prompt="What is the capital of India?"
        ),

        InferenceRequest(
            prompt="Explain machine learning."
        ),

        InferenceRequest(
            prompt=(
                "Design a distributed system architecture "
                "and optimize its inference latency."
            )
        ),

        InferenceRequest(
            prompt=(
                "Debug this Python function "
                "and optimize the algorithm."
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
            prompt="Describe the uploaded image.",
            modality=Modality.IMAGE
        ),

        InferenceRequest(
            prompt="Transcribe this audio.",
            modality=Modality.AUDIO
        )
    ]

    for request in requests:

        result = analyzer.analyze(request)

        print("\n" + "=" * 70)

        print("REQUEST:", request.prompt)

        print(
            "TASK:",
            result.task_category.value
        )

        print(
            "COMPLEXITY:",
            result.complexity.value
        )

        print(
            "COMPLEXITY SCORE:",
            result.complexity_score
        )

        print(
            "RISK:",
            result.risk_level.value
        )

        print(
            "MODALITY:",
            result.modality.value
        )

        print(
            "RETRIEVAL:",
            result.retrieval_required
        )

        print(
            "CAPABILITIES:",
            sorted(
                capability.value
                for capability
                in result.required_capabilities
            )
        )

        print(
            "ENHANCED VERIFICATION:",
            result.enhanced_verification_required
        )

        print(
            "ESTIMATED INPUT TOKENS:",
            result.estimated_input_tokens
        )

        print(
            "ANALYSIS LATENCY:",
            round(
                result.analysis_latency_ms,
                4
            ),
            "ms"
        )

        print(
            "REASONS:",
            result.reasoning
        )

    print("\nRequest intelligence checks completed.")


if __name__ == "__main__":
    main()