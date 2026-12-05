import math


VISION_MODEL_ID = "qwen/qwen3.8-27b"
AUDIO_MODEL_ID = "whisper-large-v3-turbo"

VISION_INPUT_PRICE_PER_MILLION = 0.80
VISION_OUTPUT_PRICE_PER_MILLION = 4.00

VISION_CONTEXT_LIMIT = 131072
VISION_MAX_OUTPUT_TOKENS = 16384

VISION_DEFAULT_OUTPUT_TOKENS = 512
VISION_REQUEST_MAX_OUTPUT_TOKENS = 1000

IMAGE_ESTIMATED_TOKENS = 2048

AUDIO_PRICE_PER_HOUR = 0.04
AUDIO_MIN_BILLABLE_SECONDS = 10.0

MAX_IMAGE_BYTES = 5 * 1024 * 1024
MAX_IMAGE_DIMENSION = 2048

MAX_AUDIO_BYTES = 10 * 1024 * 1024
MAX_AUDIO_DURATION_SECONDS = 120.0

SUPPORTED_IMAGE_FORMATS = {
    "PNG": "image/png",
    "JPEG": "image/jpeg"
}


def estimate_vision_cost(
    text_input_tokens: int,
    output_tokens: int,
    image_count: int = 1
) -> float:

    if min(
        text_input_tokens,
        output_tokens,
        image_count
    ) < 0:
        raise ValueError(
            "Token counts cannot be negative"
        )

    input_tokens = (
        text_input_tokens
        + image_count * IMAGE_ESTIMATED_TOKENS
    )

    return (
        input_tokens
        * VISION_INPUT_PRICE_PER_MILLION
        / 1_000_000
        + output_tokens
        * VISION_OUTPUT_PRICE_PER_MILLION
        / 1_000_000
    )


def estimate_audio_cost(
    duration_seconds: float
) -> float:

    if (
        not math.isfinite(duration_seconds)
        or duration_seconds <= 0
    ):
        raise ValueError(
            "Audio duration must be positive and finite"
        )

    billable_seconds = max(
        AUDIO_MIN_BILLABLE_SECONDS,
        duration_seconds
    )

    return (
        billable_seconds
        / 3600
        * AUDIO_PRICE_PER_HOUR
    )