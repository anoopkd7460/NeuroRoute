from fastapi import APIRouter

from app.models.registry import get_model_registry


router = APIRouter(tags=["Models"])


@router.get("/models")
async def list_models():
    registry = get_model_registry()

    models = registry.list_models(
        enabled_only=False
    )

    return {
        "success": True,
        "count": len(models),
        "models": [
            model.model_dump(mode="json")
            for model in models
        ]
    }