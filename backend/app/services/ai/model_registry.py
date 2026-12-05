from typing import Dict, Optional, List
from app.services.ai.base import BaseAIModel

class ModelRegistry:
    """
    Central registry for medical AI models.
    Supports dynamic registration and hot-swapping of diagnostic modalities.
    """
    _instance = None
    _models: Dict[str, BaseAIModel] = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ModelRegistry, cls).__new__(cls)
            cls._models = {}
        return cls._instance

    @classmethod
    def register(cls, modality_key: str, model_instance: BaseAIModel):
        cls._models[modality_key] = model_instance
        print(f"[ModelRegistry] Registered model '{model_instance.name}' (v{model_instance.version}) for modality '{modality_key}'")

    @classmethod
    def get_model(cls, modality_key: str) -> Optional[BaseAIModel]:
        return cls._models.get(modality_key)

    @classmethod
    def list_models(cls) -> List[Dict[str, any]]:
        return [
            {
                "modality": k,
                "name": m.name,
                "version": m.version,
                "metrics": m.get_benchmark_metrics()
            }
            for k, m in cls._models.items()
        ]

registry = ModelRegistry()
