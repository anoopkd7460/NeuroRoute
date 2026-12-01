import wave

from io import BytesIO

import pytest

from PIL import Image

from app.core.exceptions import InvalidRequestError

from app.multimodal.config import (
    MAX_IMAGE_BYTES,
    MAX_AUDIO_BYTES,
    estimate_vision_cost,
    estimate_audio_cost
)

from app.multimodal.media import MediaValidator


def make_image(
    image_format="PNG",
    size=(64, 64)
):

    buffer = BytesIO()

    Image.new(
        "RGB",
        size,
        color="red"
    ).save(
        buffer,
        format=image_format
    )

    return buffer.getvalue()


def make_audio(
    duration=1,
    sample_rate=8000,
    channels=1
):

    buffer = BytesIO()

    with wave.open(
        buffer,
        "wb"
    ) as audio:

        audio.setnchannels(channels)
        audio.setsampwidth(2)
        audio.setframerate(sample_rate)

        frames = int(
            duration * sample_rate
        )

        audio.writeframes(
            b"\x00\x00"
            * frames
            * channels
        )

    return buffer.getvalue()


@pytest.fixture
def validator():
    return MediaValidator()


def test_valid_png(validator):

    image = validator.validate_image(
        "sample.png",
        make_image()
    )

    assert image.mime_type == "image/png"
    assert image.width == 64
    assert image.height == 64


def test_valid_jpeg(validator):

    image = validator.validate_image(
        "sample.jpg",
        make_image("JPEG")
    )

    assert image.mime_type == "image/jpeg"


def test_image_data_url(validator):

    image = validator.validate_image(
        "sample.png",
        make_image()
    )

    assert image.to_data_url().startswith(
        "data:image/png;base64,"
    )


def test_empty_image(validator):

    with pytest.raises(InvalidRequestError):

        validator.validate_image(
            "sample.png",
            b""
        )


def test_corrupted_image(validator):

    with pytest.raises(InvalidRequestError):

        validator.validate_image(
            "sample.png",
            b"invalid image"
        )


def test_image_format_mismatch(validator):

    with pytest.raises(InvalidRequestError):

        validator.validate_image(
            "sample.jpg",
            make_image("PNG")
        )


def test_image_unsupported_extension(validator):

    with pytest.raises(InvalidRequestError):

        validator.validate_image(
            "sample.gif",
            make_image()
        )


def test_image_size_limit(validator):

    with pytest.raises(InvalidRequestError):

        validator.validate_image(
            "sample.png",
            b"x" * (MAX_IMAGE_BYTES + 1)
        )


def test_image_dimension_limit(validator):

    with pytest.raises(InvalidRequestError):

        validator.validate_image(
            "sample.png",
            make_image(
                size=(2049, 64)
            )
        )


def test_valid_audio(validator):

    audio = validator.validate_audio(
        "sample.wav",
        make_audio(duration=2)
    )

    assert audio.duration_seconds == 2
    assert audio.sample_rate == 8000
    assert audio.channels == 1


def test_empty_audio(validator):

    with pytest.raises(InvalidRequestError):

        validator.validate_audio(
            "sample.wav",
            b""
        )


def test_invalid_audio(validator):

    with pytest.raises(InvalidRequestError):

        validator.validate_audio(
            "sample.wav",
            b"invalid audio"
        )


def test_audio_size_limit(validator):

    with pytest.raises(InvalidRequestError):

        validator.validate_audio(
            "sample.wav",
            b"x" * (MAX_AUDIO_BYTES + 1)
        )


def test_audio_duration_limit(validator):

    with pytest.raises(InvalidRequestError):

        validator.validate_audio(
            "sample.wav",
            make_audio(duration=121)
        )


def test_audio_unsupported_extension(validator):

    with pytest.raises(InvalidRequestError):

        validator.validate_audio(
            "sample.mp3",
            make_audio()
        )


def test_truncated_audio(validator):

    content = make_audio()

    with pytest.raises(InvalidRequestError):

        validator.validate_audio(
            "sample.wav",
            content[:-100]
        )


def test_media_filename_sanitization(validator):

    image = validator.validate_image(
        r"C:\private\folder\sample.png",
        make_image()
    )

    assert image.filename == "sample.png"


def test_vision_cost_estimation():

    cost = estimate_vision_cost(
        text_input_tokens=100,
        output_tokens=50
    )

    expected = (
        (100 + 2048) * 0.80 / 1_000_000
        + 50 * 4.00 / 1_000_000
    )

    assert cost == pytest.approx(expected)


def test_audio_minimum_billable_duration():

    assert estimate_audio_cost(
        3.579
    ) == pytest.approx(
        10 / 3600 * 0.04
    )


def test_audio_normal_duration_cost():

    assert estimate_audio_cost(
        60
    ) == pytest.approx(
        60 / 3600 * 0.04
    )


@pytest.mark.parametrize(
    "duration",
    [0, -1, float("inf"), float("nan")]
)
def test_invalid_audio_cost_duration(duration):

    with pytest.raises(ValueError):

        estimate_audio_cost(duration)