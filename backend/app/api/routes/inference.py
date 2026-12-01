from fastapi import APIRouter, Depends

from app.api.schemas.inference import InferenceRequest
from app.services.inference_service import (
    InferenceService,
    get_inference_service
)
from app.workflow.state import WorkflowResult


router = APIRouter(tags=["Inference"])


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