from fastapi import APIRouter
from app.services.ai.model_registry import registry

router = APIRouter(prefix="/models", tags=["AI Models"])

@router.get("/")
def get_models_overview():
    """Return all active diagnostic AI models and their validation benchmarks."""
    models_list = registry.list_models()
    return {
        "status": "online",
        "total_active_models": len(models_list),
        "models": models_list
    }

@router.get("/{modality}")
def get_model_details(modality: str):
    model = registry.get_model(modality)
    if not model:
        return {"error": f"Model for modality '{modality}' not found"}
    return {
        "modality": modality,
        "name": model.name,
        "version": model.version,
        "metrics": model.get_benchmark_metrics()
    }
