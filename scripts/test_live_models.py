import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(ROOT / "backend")
)

from app.models.base_provider import (
    ModelMessage,
    ModelRequest
)

from app.models.groq_provider import GroqProvider
from app.models.registry import get_model_registry


def main():
    registry = get_model_registry()

    provider = GroqProvider()

    try:
        available = set(provider.list_models())

        for model in registry.list_models():
            if model.model_id not in available:
                raise RuntimeError(
                    f"Unavailable: {model.model_id}"
                )

            request = ModelRequest(
                model_id=model.model_id,
                messages=[
                    ModelMessage(
                        role="system",
                        content=(
                            "You are a concise AI assistant."
                        )
                    ),
                    ModelMessage(
                        role="user",
                        content=(
                            "Explain machine learning "
                            "in two sentences."
                        )
                    )
                ],
                max_output_tokens=512,
                temperature=0.2,
                timeout_seconds=30
            )

            response = provider.generate(request)

            print("\n" + "=" * 60)

            print("MODEL:", response.model_id)
            print("TIER:", model.model_tier.value)
            print("ANSWER:", response.content)
            print(
                "LATENCY:",
                round(response.latency_ms, 2),
                "ms"
            )
            print("FINISH:", response.finish_reason)

            usage = response.token_usage

            if usage is not None:
                cost = model.estimate_cost(
                    usage.input_tokens,
                    usage.output_tokens
                )

                print("INPUT TOKENS:", usage.input_tokens)
                print("OUTPUT TOKENS:", usage.output_tokens)
                print("TOTAL TOKENS:", usage.total_tokens)
                print(
                    "ESTIMATED COST:",
                    f"${cost:.8f}"
                )
            else:
                print("TOKEN USAGE: Unavailable")
                print("ESTIMATED COST: Unavailable")

        print("\nLive model checks passed.")

    finally:
        provider.close()


if __name__ == "__main__":
    main()