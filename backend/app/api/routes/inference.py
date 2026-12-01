from fastapi import APIRouter

from app.api.schemas.inference import (
    InferenceRequest,
    InferenceResponse
)
from app.core.exceptions import NeuroRouteError


router = APIRouter(tags=["Inference"])


@router.post(
    "/inference",
    response_model=InferenceResponse
)
async def run_inference(request: InferenceRequest):
    raise NeuroRouteError(
        message="Inference engine is not implemented yet",
        code="INFERENCE_NOT_READY",
        status_code=501
    )