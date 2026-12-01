from pydantic import (
    BaseModel,
    Field,
    InstanceOf,
    model_validator
)

from app.api.schemas.inference import (
    InferenceRequest,
    Modality
)

from app.multimodal.media import (
    ImageInput,
    AudioInput
)


class MediaMetadata(BaseModel):
    filename: str
    mime_type: str

    size_bytes: int = Field(
        ge=0
    )

    width: int | None = Field(
        default=None,
        gt=0
    )

    height: int | None = Field(
        default=None,
        gt=0
    )

    duration_seconds: float | None = Field(
        default=None,
        gt=0
    )

    sample_rate: int | None = Field(
        default=None,
        gt=0
    )

    channels: int | None = Field(
        default=None,
        gt=0
    )


class MultimodalInferenceRequest(InferenceRequest):

    media: (
        InstanceOf[ImageInput]
        | InstanceOf[AudioInput]
    ) = Field(
        exclude=True,
        repr=False
    )

    audio_language: str | None = Field(
        default=None,
        pattern=r"^[a-z]{2}$"
    )

    @model_validator(mode="after")
    def validate_media_modality(self):

        if self.document_ids:
            raise ValueError(
                "Mixed document and media requests "
                "are not supported"
            )

        if self.modality == Modality.IMAGE:

            if not isinstance(
                self.media,
                ImageInput
            ):
                raise ValueError(
                    "IMAGE modality requires an image"
                )

            if self.audio_language is not None:
                raise ValueError(
                    "Audio language is not applicable to images"
                )

        elif self.modality == Modality.AUDIO:

            if not isinstance(
                self.media,
                AudioInput
            ):
                raise ValueError(
                    "AUDIO modality requires audio"
                )

        else:

            raise ValueError(
                "Multimodal requests require "
                "IMAGE or AUDIO modality"
            )

        return self

    def get_media_metadata(self) -> MediaMetadata:

        media = self.media

        if isinstance(media, ImageInput):

            return MediaMetadata(
                filename=media.filename,
                mime_type=media.mime_type,
                size_bytes=media.size_bytes,
                width=media.width,
                height=media.height
            )

        return MediaMetadata(
            filename=media.filename,
            mime_type=media.mime_type,
            size_bytes=media.size_bytes,
            duration_seconds=media.duration_seconds,
            sample_rate=media.sample_rate,
            channels=media.channels
        )