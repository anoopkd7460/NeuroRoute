import sys
from pathlib import Path

from openai import OpenAI


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import get_settings


def main():
    settings = get_settings()

    api_key = settings.GROQ_API_KEY.get_secret_value()

    if not api_key:
        raise SystemExit("GROQ_API_KEY is missing")

    client = OpenAI(
        api_key=api_key,
        base_url=settings.GROQ_BASE_URL,
        timeout=30,
        max_retries=0
    )

    try:
        response = client.models.list()

        available_models = {
            model.id for model in response.data
        }

        print("\nAvailable Groq models:\n")

        for model_id in sorted(available_models):
            print(model_id)

        configured_models = {
            "FAST": settings.FAST_MODEL_ID,
            "STRONG": settings.STRONG_MODEL_ID
        }

        print("\nConfigured models:\n")

        missing = []

        for tier, model_id in configured_models.items():
            available = model_id in available_models

            print(
                f"{tier}: {model_id} | "
                f"{'AVAILABLE' if available else 'UNAVAILABLE'}"
            )

            if not available:
                missing.append(tier)

        if missing:
            raise SystemExit(
                f"Unavailable model tiers: {', '.join(missing)}"
            )

        print("\nProvider connectivity check passed.")

    finally:
        client.close()


if __name__ == "__main__":
    main()