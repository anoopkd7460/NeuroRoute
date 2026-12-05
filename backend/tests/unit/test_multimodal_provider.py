from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

from app.core.exceptions import (
    InvalidRequestError,
    ProviderError
)

from app.multimodal.config import (
    VISION_MODEL_ID,
    AUDIO_MODEL_ID,
    VISION_MAX_OUTPUT_TOKENS
)

from app.multimodal.media import (
    ImageInput,
    AudioInput
)

from app.multimodal.provider import (
    MultimodalProvider
)


@pytest.fixture
def client():

    client = MagicMock()

    client.chat.completions.create.return_value = (
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content="Left is red and right is blue."
                    ),
                    finish_reason="stop"
                )
            ],
            usage=SimpleNamespace(
                prompt_tokens=1314,
                completion_tokens=13,
                total_tokens=1327
            )
        )
    )

    client.audio.transcriptions.create.return_value = (
        SimpleNamespace(
            text=(
                "The quarterly revenue was "
                "12 million rupees."
            )
        )
    )

    return client


@pytest.fixture
def provider(client):

    return MultimodalProvider(
        client=client
    )


@pytest.fixture
def image():

    return ImageInput(
        filename="sample.png",
        mime_type="image/png",
        width=256,
        height=256,
        size_bytes=3,
        content=b"abc"
    )


@pytest.fixture
def audio():

    return AudioInput(
        filename="sample.wav",
        mime_type="audio/wav",
        duration_seconds=3.579,
        sample_rate=22050,
        channels=1,
        sample_width=2,
        size_bytes=3,
        content=b"abc"
    )


def test_vision_response(
    provider,
    image
):

    response = provider.analyze_image(
        "Identify the colors",
        image
    )

    assert response.model_id == VISION_MODEL_ID

    assert response.content == (
        "Left is red and right is blue."
    )

    assert response.finish_reason == "stop"

    assert response.token_usage.total_tokens == 1327


def test_vision_request_payload(
    provider,
    image,
    client
):

    provider.analyze_image(
        "Identify the colors",
        image,
        max_output_tokens=256
    )

    kwargs = (
        client.chat.completions.create
        .call_args.kwargs
    )

    assert kwargs["model"] == VISION_MODEL_ID

    assert kwargs["max_completion_tokens"] == 256

    assert kwargs["messages"][1]["content"][0][
        "text"
    ] == "Identify the colors"

    image_url = kwargs["messages"][1][
        "content"
    ][1]["image_url"]["url"]

    assert image_url.startswith(
        "data:image/png;base64,"
    )


def test_missing_vision_token_usage(
    provider,
    image,
    client
):

    client.chat.completions.create.return_value.usage = (
        None
    )

    response = provider.analyze_image(
        "Describe this image",
        image
    )

    assert response.token_usage is None


def test_empty_vision_answer(
    provider,
    image,
    client
):

    response = (
        client.chat.completions.create.return_value
    )

    response.choices[0].message.content = ""

    with pytest.raises(ProviderError):

        provider.analyze_image(
            "Describe this image",
            image
        )


def test_vision_no_choices(
    provider,
    image,
    client
):

    client.chat.completions.create.return_value.choices = []

    with pytest.raises(ProviderError):

        provider.analyze_image(
            "Describe this image",
            image
        )


def test_empty_vision_prompt(
    provider,
    image,
    client
):

    with pytest.raises(InvalidRequestError):

        provider.analyze_image(
            "   ",
            image
        )

    client.chat.completions.create.assert_not_called()


def test_invalid_vision_output_limit(
    provider,
    image
):

    with pytest.raises(InvalidRequestError):

        provider.analyze_image(
            "Describe this image",
            image,
            max_output_tokens=(
                VISION_MAX_OUTPUT_TOKENS + 1
            )
        )


def test_vision_provider_failure(
    provider,
    image,
    client
):

    client.chat.completions.create.side_effect = (
        RuntimeError("Provider unavailable")
    )

    with pytest.raises(ProviderError):

        provider.analyze_image(
            "Describe this image",
            image
        )


def test_audio_transcription(
    provider,
    audio
):

    result = provider.transcribe_audio(
        audio,
        language="en"
    )

    assert result.model_id == AUDIO_MODEL_ID

    assert "12 million rupees" in result.text

    assert result.duration_seconds == 3.579

    assert result.estimated_cost_usd == pytest.approx(
        10 / 3600 * 0.04
    )


def test_audio_request_payload(
    provider,
    audio,
    client
):

    provider.transcribe_audio(
        audio,
        language="en"
    )

    kwargs = (
        client.audio.transcriptions.create
        .call_args.kwargs
    )

    assert kwargs["model"] == AUDIO_MODEL_ID

    assert kwargs["language"] == "en"

    assert kwargs["file"] == (
        audio.filename,
        audio.content,
        audio.mime_type
    )


def test_automatic_audio_language(
    provider,
    audio,
    client
):

    provider.transcribe_audio(audio)

    kwargs = (
        client.audio.transcriptions.create
        .call_args.kwargs
    )

    assert "language" not in kwargs


def test_empty_audio_transcript(
    provider,
    audio,
    client
):

    client.audio.transcriptions.create.return_value.text = ""

    with pytest.raises(ProviderError):

        provider.transcribe_audio(audio)


def test_audio_provider_failure(
    provider,
    audio,
    client
):

    client.audio.transcriptions.create.side_effect = (
        RuntimeError("Provider unavailable")
    )

    with pytest.raises(ProviderError):

        provider.transcribe_audio(audio)


def test_invalid_provider_timeout(
    provider,
    audio,
    client
):

    with pytest.raises(InvalidRequestError):

        provider.transcribe_audio(
            audio,
            timeout_seconds=0
        )

    client.audio.transcriptions.create.assert_not_called()


def test_injected_client_not_closed(
    provider,
    client
):

    provider.close()

    client.close.assert_not_called()


def test_vision_default_output_tokens(provider, image, client):

    provider.analyze_image(
        "Describe this image",
        image
    )

    kwargs = client.chat.completions.create.call_args.kwargs

    assert kwargs["max_completion_tokens"] == 512


def test_vision_accepts_provider_token_limit(provider, image, client):

    provider.analyze_image(
        "Describe this image",
        image,
        max_output_tokens=1000
    )

    kwargs = client.chat.completions.create.call_args.kwargs

    assert kwargs["max_completion_tokens"] == 1000


@pytest.mark.parametrize(
    "max_output_tokens",
    [0, 1001, 1024, 8192]
)
def test_vision_rejects_invalid_provider_token_limit(
    provider,
    image,
    client,
    max_output_tokens
):

    with pytest.raises(InvalidRequestError):

        provider.analyze_image(
            "Describe this image",
            image,
            max_output_tokens=max_output_tokens
        )

    client.chat.completions.create.assert_not_called()
