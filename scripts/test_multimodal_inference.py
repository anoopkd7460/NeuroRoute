import json
import os
import re
import sys

from io import BytesIO
from pathlib import Path

import httpx

from PIL import Image


BASE_URL = "http://127.0.0.1:8000"

AUDIO_PATH = (
    Path(os.environ["TEMP"])
    / "neuroroute_sample_audio.wav"
)


def create_image():

    image = Image.new(
        "RGB",
        (256, 256),
        "red"
    )

    image.paste(
        (0, 0, 255),
        (128, 0, 256, 256)
    )

    buffer = BytesIO()

    image.save(
        buffer,
        format="PNG"
    )

    return buffer.getvalue()


def print_result(response):

    print("HTTP STATUS:", response.status_code)

    data = response.json()

    print("SUCCESS:", data.get("success"))
    print("STATUS:", data.get("status"))
    print("ROUTE:", data.get("route"))
    print("MODEL:", data.get("selected_model"))
    print("ANSWER:", data.get("answer"))

    print(
        "VERIFICATION:",
        data.get("verification")
    )

    print(
        "METRICS:",
        json.dumps(
            data.get("metrics"),
            indent=2
        )
    )

    print("\nEXECUTION NODES:")

    for node_id, node in data.get(
        "node_results",
        {}
    ).items():

        print(
            f"{node_id}: "
            f"{node['status']} | "
            f"{node['latency_ms']:.2f} ms"
        )

        if node_id == "audio_transcription":

            print(
                "TRANSCRIPT:",
                node.get("content")
            )

    print("ERRORS:", data.get("errors", data.get("error")))

    return data


def test_image(client):

    print("\n" + "=" * 60)
    print("IMAGE INFERENCE TEST")

    response = client.post(
        "/api/inference/multimodal",

        data={
            "prompt": (
                "Identify the colors on the "
                "left and right halves of this image."
            ),
            "modality": "IMAGE",
            "max_cost_usd": "0.01",
            "max_output_tokens": "256",
            "max_latency_seconds": "60",
            "allow_escalation": "false"
        },

        files={
            "file": (
                "sample.png",
                create_image(),
                "image/png"
            )
        }
    )

    data = print_result(response)

    answer = (
        data.get("answer") or ""
    ).casefold()

    nodes = data.get("node_results", {})

    metrics = data.get("metrics") or {}

    valid = (
        response.status_code == 200
        and data.get("success") is True
        and data.get("route") == "IMAGE"
        and data.get("selected_model") == "qwen/qwen3.8-27b"
        and "red" in answer
        and "blue" in answer
        and "left" in answer
        and "right" in answer
        and nodes.get("media_validation", {}).get("status")
        == "SUCCESS"
        and nodes.get("primary_inference", {}).get("status")
        == "SUCCESS"
        and metrics.get("budget_exceeded") is False
        and metrics.get("deadline_exceeded") is False
    )

    print(
        "\nIMAGE VALIDATION:",
        "PASSED" if valid else "FAILED"
    )

    return valid


def test_audio(client):

    print("\n" + "=" * 60)
    print("AUDIO INFERENCE TEST")

    if not AUDIO_PATH.exists():

        print("Audio sample not found:", AUDIO_PATH)

        return False

    with AUDIO_PATH.open("rb") as file:

        response = client.post(
            "/api/inference/multimodal",

            data={
                "prompt": (
                    "What was the quarterly "
                    "revenue mentioned in this audio?"
                ),
                "modality": "AUDIO",
                "audio_language": "en",
                "max_cost_usd": "0.01",
                "max_output_tokens": "1024",
                "max_latency_seconds": "60",
                "allow_escalation": "true"
            },

            files={
                "file": (
                    AUDIO_PATH.name,
                    file,
                    "audio/wav"
                )
            }
        )

    data = print_result(response)

    answer = (
        data.get("answer") or ""
    ).casefold()

    nodes = data.get("node_results", {})

    metrics = data.get("metrics") or {}

    transcription = nodes.get(
        "audio_transcription",
        {}
    )

    valid = (
        response.status_code == 200
        and data.get("success") is True
        and data.get("route") == "AUDIO"
        and transcription.get("status") == "SUCCESS"
        and transcription.get("model_id")
        == "whisper-large-v3-turbo"
        and "million" in answer
        and bool(
            re.search(
                r"\b(?:12|twelve)\b",
                answer
            )
        )
        and nodes.get("primary_inference", {}).get("status")
        == "SUCCESS"
        and metrics.get("total_attempts", 0) >= 2
        and metrics.get("budget_exceeded") is False
        and metrics.get("deadline_exceeded") is False
    )

    print(
        "\nAUDIO VALIDATION:",
        "PASSED" if valid else "FAILED"
    )

    return valid


def test_invalid_media(client):

    print("\n" + "=" * 60)
    print("INVALID MEDIA TEST")

    response = client.post(
        "/api/inference/multimodal",

        data={
            "prompt": "Describe this image",
            "modality": "IMAGE"
        },

        files={
            "file": (
                "invalid.png",
                b"invalid image content",
                "image/png"
            )
        }
    )

    print("HTTP STATUS:", response.status_code)

    valid = response.status_code == 400

    print(
        "INVALID MEDIA VALIDATION:",
        "PASSED" if valid else "FAILED"
    )

    return valid


def test_budget_rejection(client):

    print("\n" + "=" * 60)
    print("BUDGET REJECTION TEST")

    response = client.post(
        "/api/inference/multimodal",

        data={
            "prompt": "Describe this image",
            "modality": "IMAGE",
            "max_cost_usd": "0",
            "max_output_tokens": "256"
        },

        files={
            "file": (
                "sample.png",
                create_image(),
                "image/png"
            )
        }
    )

    print("HTTP STATUS:", response.status_code)

    valid = response.status_code == 422

    print(
        "BUDGET VALIDATION:",
        "PASSED" if valid else "FAILED"
    )

    return valid


def main():

    print("Starting NeuroRoute multimodal validation...")

    with httpx.Client(
        base_url=BASE_URL,
        timeout=90
    ) as client:

        health = client.get("/api/health")

        health.raise_for_status()

        print("HEALTH:", health.json())

        results = [
            test_image(client),
            test_audio(client),
            test_invalid_media(client),
            test_budget_rejection(client)
        ]

    passed = sum(results)

    print("\n" + "=" * 60)
    print("MULTIMODAL VALIDATION SUMMARY")
    print("TOTAL:", len(results))
    print("PASSED:", passed)
    print("FAILED:", len(results) - passed)

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())