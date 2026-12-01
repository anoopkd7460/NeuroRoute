import base64
import re
import struct
import sys
import wave
import zlib

from pathlib import Path
from time import perf_counter

from openai import OpenAI


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(
    0,
    str(ROOT / "backend")
)

from app.core.config import get_settings


VISION_MODEL = "qwen/qwen3.8-27b"
AUDIO_MODEL = "whisper-large-v3-turbo"


def png_chunk(kind, data):

    return (
        struct.pack(">I", len(data))
        + kind
        + data
        + struct.pack(
            ">I",
            zlib.crc32(kind + data) & 0xFFFFFFFF
        )
    )


def create_test_image():

    width = 256
    height = 256

    red = bytes([255, 0, 0])
    blue = bytes([0, 0, 255])

    row = (
        b"\x00"
        + red * (width // 2)
        + blue * (width // 2)
    )

    raw = row * height

    header = struct.pack(
        ">IIBBBBB",
        width,
        height,
        8,
        2,
        0,
        0,
        0
    )

    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", header)
        + png_chunk(
            b"IDAT",
            zlib.compress(raw)
        )
        + png_chunk(b"IEND", b"")
    )


def print_error(exc):

    print("ERROR TYPE:", type(exc).__name__)

    print(
        "HTTP STATUS:",
        getattr(exc, "status_code", None)
    )

    print(
        "ERROR CODE:",
        getattr(exc, "code", None)
    )

    message = getattr(exc, "message", None)

    if message:
        print("MESSAGE:", message)


def test_vision(client):

    print("\n" + "=" * 65)
    print("VISION MODEL VALIDATION")
    print("MODEL:", VISION_MODEL)

    image = create_test_image()

    encoded = base64.b64encode(
        image
    ).decode("ascii")

    image_url = (
        "data:image/png;base64,"
        + encoded
    )

    started = perf_counter()

    try:

        response = client.chat.completions.create(
            model=VISION_MODEL,

            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": (
                                "Identify the colors on "
                                "the left and right halves "
                                "of this image. Answer "
                                "in one short sentence."
                            )
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": image_url
                            }
                        }
                    ]
                }
            ],

            temperature=0.7,

            max_completion_tokens=256,

            extra_body={
                "reasoning_effort": "none"
            },

            timeout=60
        )

        elapsed = (
            perf_counter() - started
        ) * 1000

        choice = response.choices[0]

        answer = (
            choice.message.content or ""
        ).strip()

        usage = response.usage

        print("ANSWER:", ascii(answer))
        print("FINISH REASON:", choice.finish_reason)
        print("LATENCY MS:", round(elapsed, 2))

        if usage is not None:

            input_tokens = usage.prompt_tokens
            output_tokens = usage.completion_tokens

            cost = (
                input_tokens * 0.80 / 1_000_000
                + output_tokens * 4.00 / 1_000_000
            )

            print("INPUT TOKENS:", input_tokens)
            print("OUTPUT TOKENS:", output_tokens)
            print("TOTAL TOKENS:", usage.total_tokens)
            print("ESTIMATED COST USD:", round(cost, 8))

        normalized = answer.casefold()

        valid = (
            bool(re.search(r"\bred\b", normalized))
            and bool(re.search(r"\bblue\b", normalized))
            and choice.finish_reason == "stop"
        )

        print(
            "VISION VALIDATION:",
            "PASSED" if valid else "FAILED"
        )

        return valid

    except Exception as exc:

        print_error(exc)

        print("VISION VALIDATION: FAILED")

        return False


def test_audio(client, audio_path):

    print("\n" + "=" * 65)
    print("AUDIO MODEL VALIDATION")
    print("MODEL:", AUDIO_MODEL)

    if not audio_path.is_file():

        print("ERROR: Audio sample does not exist")

        return False

    try:

        with wave.open(
            str(audio_path),
            "rb"
        ) as audio:

            duration = (
                audio.getnframes()
                / audio.getframerate()
            )

        print("FILE:", audio_path.name)
        print("DURATION SECONDS:", round(duration, 3))
        print("SIZE BYTES:", audio_path.stat().st_size)

        started = perf_counter()

        with audio_path.open("rb") as file:

            response = client.audio.transcriptions.create(
                model=AUDIO_MODEL,
                file=file,
                language="en",
                temperature=0,
                response_format="json",
                timeout=60
            )

        elapsed = (
            perf_counter() - started
        ) * 1000

        transcript = response.text.strip()

        estimated_billable_seconds = max(
            10.0,
            duration
        )

        estimated_cost = (
            estimated_billable_seconds
            / 3600
            * 0.04
        )

        print("TRANSCRIPT:", ascii(transcript))
        print("LATENCY MS:", round(elapsed, 2))

        print(
            "ESTIMATED COST USD:",
            round(estimated_cost, 8)
        )

        normalized = transcript.casefold()

        valid = (
            "revenue" in normalized
            and "million" in normalized
            and bool(
                re.search(
                    r"\b(?:twelve|12)\b",
                    normalized
                )
            )
        )

        print(
            "AUDIO VALIDATION:",
            "PASSED" if valid else "FAILED"
        )

        return valid

    except Exception as exc:

        print_error(exc)

        print("AUDIO VALIDATION: FAILED")

        return False


def main():

    print("Starting multimodal provider validation...")

    if len(sys.argv) != 2:

        print(
            "Usage: python check_multimodal_provider.py "
            "<audio_file.wav>"
        )

        return 1

    settings = get_settings()

    secret = settings.GROQ_API_KEY

    if secret is None:

        print("ERROR: Groq API key is missing")

        return 1

    api_key = secret.get_secret_value()

    if not api_key.strip():

        print("ERROR: Groq API key is empty")

        return 1

    audio_path = Path(sys.argv[1])

    client = OpenAI(
        api_key=api_key,
        base_url=settings.GROQ_BASE_URL,
        max_retries=0,
        timeout=60
    )

    try:

        print("\nDISCOVERING PROVIDER MODELS")

        try:

            models = client.models.list()

            available = {
                model.id
                for model in models.data
            }

            print(
                "VISION MODEL LISTED:",
                VISION_MODEL in available
            )

            print(
                "AUDIO MODEL LISTED:",
                AUDIO_MODEL in available
            )

        except Exception as exc:

            print_error(exc)

        vision_passed = test_vision(client)

        audio_passed = test_audio(
            client,
            audio_path
        )

        print("\n" + "=" * 65)
        print("MULTIMODAL PROVIDER VALIDATION SUMMARY")

        print(
            "VISION:",
            "PASSED" if vision_passed else "FAILED"
        )

        print(
            "AUDIO:",
            "PASSED" if audio_passed else "FAILED"
        )

        passed = int(vision_passed) + int(audio_passed)

        print("TOTAL: 2")
        print("PASSED:", passed)
        print("FAILED:", 2 - passed)

        return 0 if passed == 2 else 1

    finally:

        client.close()


if __name__ == "__main__":
    sys.exit(main())
