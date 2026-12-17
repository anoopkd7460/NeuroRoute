import os
import secrets
from fastapi import Header, HTTPException

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    UploadFile
)

from pydantic import ValidationError

from app.api.schemas.inference import (
    ExecutionConstraints,
    InferenceRequest,
    Modality
)

from app.api.schemas.multimodal import (
    MultimodalInferenceRequest
)

from app.core.exceptions import InvalidRequestError

from app.multimodal.config import (
    MAX_IMAGE_BYTES,
    MAX_AUDIO_BYTES,
    VISION_DEFAULT_OUTPUT_TOKENS,
    VISION_REQUEST_MAX_OUTPUT_TOKENS
)

from app.multimodal.media import MediaValidator

from app.services.inference_service import (
    InferenceService,
    get_inference_service
)

from app.workflow.state import WorkflowResult


def require_private_service(authorization: str | None = Header(default=None)):
    token = os.environ.get("VEDARO_SERVICE_TOKEN", "")
    if len(token) < 32:
        raise HTTPException(status_code=503, detail="Private inference unavailable")
    if not secrets.compare_digest((authorization or "").encode(), ("Bearer " + token).encode()):
        raise HTTPException(status_code=401, detail="Unauthorized")


router = APIRouter(tags=["Inference"], dependencies=[Depends(require_private_service)])


@router.post(
    "/inference",
    response_model=WorkflowResult
)
def execute_inference(
    request: InferenceRequest,
    service: InferenceService = Depends(
        get_inference_service
    )
) -> WorkflowResult:

    return service.execute(request)


@router.post(
    "/inference/multimodal",
    response_model=WorkflowResult
)
def execute_multimodal_inference(
    prompt: str = Form(
        ...,
        min_length=1,
        max_length=20000
    ),

    modality: Modality = Form(...),

    file: UploadFile = File(...),

    max_cost_usd: float = Form(
        0.01,
        ge=0,
        le=10
    ),

    max_latency_seconds: float = Form(
        60,
        gt=0,
        le=600
    ),

    max_output_tokens: int | None = Form(
        None,
        gt=0,
        le=8192
    ),
    allow_escalation: bool = Form(True),

    audio_language: str | None = Form(None),

    service: InferenceService = Depends(
        get_inference_service
    )
) -> WorkflowResult:

    try:

        if max_output_tokens is None:
            max_output_tokens = (
                VISION_DEFAULT_OUTPUT_TOKENS
                if modality == Modality.IMAGE
                else 1024
            )

        if (
            modality == Modality.IMAGE
            and max_output_tokens > VISION_REQUEST_MAX_OUTPUT_TOKENS
        ):
            raise InvalidRequestError(
                "Vision inference supports a maximum of "
                f"{VISION_REQUEST_MAX_OUTPUT_TOKENS} output tokens "
                "under the current provider configuration."
            )

        validator = MediaValidator()

        filename = file.filename or ""

        if modality == Modality.IMAGE:

            content = file.file.read(
                MAX_IMAGE_BYTES + 1
            )

            media = validator.validate_image(
                filename,
                content
            )

        elif modality == Modality.AUDIO:

            content = file.file.read(
                MAX_AUDIO_BYTES + 1
            )

            media = validator.validate_audio(
                filename,
                content
            )

        else:

            raise InvalidRequestError(
                "Only IMAGE and AUDIO modalities "
                "are supported by this endpoint"
            )

        try:

            request = MultimodalInferenceRequest(
                prompt=prompt,
                modality=modality,
                media=media,
                audio_language=audio_language,

                constraints=ExecutionConstraints(
                    max_cost_usd=max_cost_usd,

                    max_latency_seconds=(
                        max_latency_seconds
                    ),

                    max_output_tokens=(
                        max_output_tokens
                    ),

                    allow_escalation=allow_escalation
                )
            )

        except ValidationError as exc:

            raise InvalidRequestError(
                "Invalid multimodal request parameters"
            ) from exc

        return service.execute(request)

    finally:

        file.file.close()