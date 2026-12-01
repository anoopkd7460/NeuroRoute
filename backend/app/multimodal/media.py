import base64
import wave

from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path

from PIL import Image, UnidentifiedImageError

from app.core.exceptions import InvalidRequestError

from app.multimodal.config import (
    MAX_IMAGE_BYTES,
    MAX_IMAGE_DIMENSION,
    MAX_AUDIO_BYTES,
    MAX_AUDIO_DURATION_SECONDS,
    SUPPORTED_IMAGE_FORMATS
)


@dataclass(frozen=True)
class ImageInput:
    filename: str
    mime_type: str
    width: int
    height: int
    size_bytes: int
    content: bytes = field(repr=False)

    def to_data_url(self) -> str:

        encoded = base64.b64encode(
            self.content
        ).decode("ascii")

        return (
            f"data:{self.mime_type};base64,"
            f"{encoded}"
        )


@dataclass(frozen=True)
class AudioInput:
    filename: str
    mime_type: str
    duration_seconds: float
    sample_rate: int
    channels: int
    sample_width: int
    size_bytes: int
    content: bytes = field(repr=False)


class MediaValidator:

    @staticmethod
    def sanitize_filename(
        filename: str
    ) -> str:

        filename = Path(
            filename.replace("\\", "/")
        ).name

        if (
            not filename
            or len(filename) > 255
            or any(ord(char) < 32 for char in filename)
        ):
            raise InvalidRequestError(
                "Invalid media filename"
            )

        return filename

    def validate_image(
        self,
        filename: str,
        content: bytes
    ) -> ImageInput:

        filename = self.sanitize_filename(
            filename
        )

        suffix = Path(filename).suffix.lower()

        if suffix not in {
            ".png", ".jpg", ".jpeg"
        }:
            raise InvalidRequestError(
                "Only PNG and JPEG images are supported"
            )

        if not content:
            raise InvalidRequestError(
                "Image is empty"
            )

        if len(content) > MAX_IMAGE_BYTES:
            raise InvalidRequestError(
                "Image exceeds the 5 MB limit"
            )

        try:

            with Image.open(
                BytesIO(content)
            ) as image:

                image_format = image.format

                if image_format not in (
                    SUPPORTED_IMAGE_FORMATS
                ):
                    raise InvalidRequestError(
                        "Unsupported image content"
                    )

                expected_format = (
                    "PNG"
                    if suffix == ".png"
                    else "JPEG"
                )

                if image_format != expected_format:
                    raise InvalidRequestError(
                        "Image extension and content mismatch"
                    )

                width, height = image.size

                if (
                    width <= 0
                    or height <= 0
                    or width > MAX_IMAGE_DIMENSION
                    or height > MAX_IMAGE_DIMENSION
                ):
                    raise InvalidRequestError(
                        "Image dimensions exceed allowed limits"
                    )

                if getattr(
                    image,
                    "n_frames",
                    1
                ) != 1:
                    raise InvalidRequestError(
                        "Animated images are not supported"
                    )

                image.verify()

            with Image.open(
                BytesIO(content)
            ) as image:
                image.load()

        except InvalidRequestError:
            raise

        except (
            UnidentifiedImageError,
            Image.DecompressionBombError,
            OSError,
            ValueError,
            SyntaxError
        ) as exc:

            raise InvalidRequestError(
                "Invalid or corrupted image"
            ) from exc

        return ImageInput(
            filename=filename,
            mime_type=SUPPORTED_IMAGE_FORMATS[
                image_format
            ],
            width=width,
            height=height,
            size_bytes=len(content),
            content=content
        )

    def validate_audio(
        self,
        filename: str,
        content: bytes
    ) -> AudioInput:

        filename = self.sanitize_filename(
            filename
        )

        if Path(filename).suffix.lower() != ".wav":
            raise InvalidRequestError(
                "Only WAV audio is supported"
            )

        if not content:
            raise InvalidRequestError(
                "Audio is empty"
            )

        if len(content) > MAX_AUDIO_BYTES:
            raise InvalidRequestError(
                "Audio exceeds the 10 MB limit"
            )

        try:

            with wave.open(
                BytesIO(content),
                "rb"
            ) as audio:

                sample_rate = audio.getframerate()
                frames = audio.getnframes()
                channels = audio.getnchannels()
                sample_width = audio.getsampwidth()

                if audio.getcomptype() != "NONE":
                    raise InvalidRequestError(
                        "Only uncompressed PCM WAV is supported"
                    )

                if channels not in (1, 2):
                    raise InvalidRequestError(
                        "Audio must be mono or stereo"
                    )

                if not 8000 <= sample_rate <= 48000:
                    raise InvalidRequestError(
                        "Unsupported audio sample rate"
                    )

                if sample_width not in (
                    1, 2, 3, 4
                ):
                    raise InvalidRequestError(
                        "Unsupported audio sample width"
                    )

                if frames <= 0:
                    raise InvalidRequestError(
                        "Audio contains no frames"
                    )

                duration = frames / sample_rate

                if duration > MAX_AUDIO_DURATION_SECONDS:
                    raise InvalidRequestError(
                        "Audio exceeds the 120-second limit"
                    )

                expected_bytes = (
                    frames
                    * channels
                    * sample_width
                )

                if expected_bytes > len(content):
                    raise InvalidRequestError(
                        "Audio frame data is incomplete"
                    )

                frame_data = audio.readframes(
                    frames
                )

                if len(frame_data) != expected_bytes:
                    raise InvalidRequestError(
                        "Audio frame data is incomplete"
                    )

        except InvalidRequestError:
            raise

        except (
            wave.Error,
            EOFError,
            OSError,
            ValueError
        ) as exc:

            raise InvalidRequestError(
                "Invalid or corrupted WAV audio"
            ) from exc

        return AudioInput(
            filename=filename,
            mime_type="audio/wav",
            duration_seconds=duration,
            sample_rate=sample_rate,
            channels=channels,
            sample_width=sample_width,
            size_bytes=len(content),
            content=content
        )