from app.services.ai.model_registry import registry, ModelRegistry
from app.services.ai.brain_mri import BrainMRIModel
from app.services.ai.heart_ecg import HeartECGModel
from app.services.ai.liver_lab import LiverLabModel
from app.services.ai.skin_burns import SkinBurnsModel

# Automatically instantiate and register active AI models
brain_model = BrainMRIModel()
heart_model = HeartECGModel()
liver_model = LiverLabModel()
burns_model = SkinBurnsModel()

registry.register("brain_mri", brain_model)
registry.register("heart_ecg", heart_model)
registry.register("liver_lab", liver_model)
registry.register("skin_burns", burns_model)

__all__ = ["registry", "ModelRegistry", "brain_model", "heart_model", "liver_model", "burns_model"]
