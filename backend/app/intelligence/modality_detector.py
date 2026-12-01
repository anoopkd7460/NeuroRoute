from pydantic import BaseModel

from app.api.schemas.inference import (
    InferenceRequest,
    Modality
)

from app.models.capabilities import ModelCapability


class ModalityResult(BaseModel):
    modality: Modality

    retrieval_required: bool

    required_capabilities: set[ModelCapability]

    reasons: list[str]


class ModalityDetector:

    def detect(
        self,
        request: InferenceRequest
    ) -> ModalityResult:

        modality = request.modality

        reasons = []

        if (
            modality == Modality.TEXT
            and request.document_ids
        ):
            modality = Modality.DOCUMENT

            reasons.append(
                "Document references supplied with request"
            )

        if modality == Modality.DOCUMENT:

            capabilities = {
                ModelCapability.TEXT,
                ModelCapability.DOCUMENT
            }

            reasons.append(
                "Document retrieval required"
            )

        elif modality == Modality.IMAGE:

            capabilities = {
                ModelCapability.VISION
            }

            reasons.append(
                "Image modality explicitly requested"
            )

        elif modality == Modality.AUDIO:

            capabilities = {
                ModelCapability.AUDIO
            }

            reasons.append(
                "Audio modality explicitly requested"
            )

        else:

            capabilities = {
                ModelCapability.TEXT
            }

            reasons.append(
                "Text-based request"
            )

        retrieval_required = (
            modality == Modality.DOCUMENT
            or bool(request.document_ids)
        )

        if retrieval_required:

            capabilities.add(
                ModelCapability.DOCUMENT
            )

            capabilities.add(
                ModelCapability.TEXT
            )

        return ModalityResult(
            modality=modality,
            retrieval_required=retrieval_required,
            required_capabilities=capabilities,
            reasons=reasons
        )