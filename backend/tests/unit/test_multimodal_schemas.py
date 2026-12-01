import wave

from io import BytesIO

import pytest

from PIL import Image
from pydantic import ValidationError

from app.api.schemas.inference import Modality

from app.api.schemas.multimodal import (
    MultimodalInferenceRequest
)

from app.multimodal.media import MediaValidator


@pytest.fixture
def image():

    buffer = BytesIO()

    Image.new(
        "RGB",
        (128, 128),
        color="red"
    ).save(
        buffer,
        format="PNG"
    )

    return MediaValidator().validate_image(
        "sample.png",
        buffer.getvalue()
    )


@pytest.fixture
def audio():

    buffer = BytesIO()

    with wave.open(
        buffer,
        "wb"
    ) as wav:

        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(8000)

        wav.writeframes(
            b"\x00\x00" * 8000
        )

    return MediaValidator().validate_audio(
        "sample.wav",
        buffer.getvalue()
    )


def test_image_request(image):

    request = MultimodalInferenceRequest(
        prompt="Describe this image",
        modality=Modality.IMAGE,
        media=image
    )

    metadata = request.get_media_metadata()

    assert request.modality == Modality.IMAGE

    assert metadata.filename == "sample.png"

    assert metadata.mime_type == "image/png"

    assert metadata.width == 128

    assert metadata.height == 128


def test_audio_request(audio):

    request = MultimodalInferenceRequest(
        prompt="Summarize this audio",
        modality=Modality.AUDIO,
        media=audio,
        audio_language="en"
    )

    metadata = request.get_media_metadata()

    assert metadata.filename == "sample.wav"

    assert metadata.duration_seconds == 1

    assert metadata.sample_rate == 8000

    assert request.audio_language == "en"


@pytest.mark.parametrize(
    "modality",
    [Modality.IMAGE, Modality.AUDIO]
)
def test_media_excluded_from_serialization(
    modality,
    image,
    audio
):

    media = (
        image
        if modality == Modality.IMAGE
        else audio
    )

    request = MultimodalInferenceRequest(
        prompt="Analyze this media",
        modality=modality,
        media=media
    )

    serialized = request.model_dump(
        mode="json"
    )

    assert "media" not in serialized

    assert "content=" not in repr(request)

    assert serialized["prompt"] == (
        "Analyze this media"
    )


def test_image_requires_image(audio):

    with pytest.raises(ValidationError):

        MultimodalInferenceRequest(
            prompt="Analyze this image",
            modality=Modality.IMAGE,
            media=audio
        )


def test_audio_requires_audio(image):

    with pytest.raises(ValidationError):

        MultimodalInferenceRequest(
            prompt="Summarize this audio",
            modality=Modality.AUDIO,
            media=image
        )


@pytest.mark.parametrize(
    "modality",
    [Modality.TEXT, Modality.DOCUMENT]
)
def test_text_modality_rejected(
    modality,
    image
):

    with pytest.raises(ValidationError):

        MultimodalInferenceRequest(
            prompt="Analyze input",
            modality=modality,
            media=image
        )


def test_document_media_mixing(image):

    with pytest.raises(ValidationError):

        MultimodalInferenceRequest(
            prompt="Analyze image and document",
            modality=Modality.IMAGE,
            media=image,
            document_ids=["document-1"]
        )


def test_image_rejects_audio_language(
    image
):

    with pytest.raises(ValidationError):

        MultimodalInferenceRequest(
            prompt="Describe this image",
            modality=Modality.IMAGE,
            media=image,
            audio_language="en"
        )


def test_invalid_language(audio):

    with pytest.raises(ValidationError):

        MultimodalInferenceRequest(
            prompt="Summarize this audio",
            modality=Modality.AUDIO,
            media=audio,
            audio_language="English"
        )


def test_raw_bytes_rejected():

    with pytest.raises(ValidationError):

        MultimodalInferenceRequest(
            prompt="Analyze image",
            modality=Modality.IMAGE,
            media=b"invalid raw data"
        )