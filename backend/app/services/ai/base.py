from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from app.schemas.schemas import AIAnalysisResult

class BaseAIModel(ABC):
    """
    Abstract Base Class for all Medical AI Diagnostic Modules.
    Allows seamlessly adding new models or diseases without altering backend core.
    """
    def __init__(self, name: str, modality: str, version: str = "1.0.0"):
        self.name = name
        self.modality = modality
        self.version = version

    @abstractmethod
    def predict(self, input_data: Any, **kwargs) -> AIAnalysisResult:
        """Execute inference on the provided input data."""
        pass

    @abstractmethod
    def generate_gradcam(self, image_path: str, target_class: Optional[str] = None) -> Optional[str]:
        """Generate Grad-CAM or visual saliency heatmap for the image input."""
        pass

    @abstractmethod
    def get_benchmark_metrics(self) -> Dict[str, Any]:
        """Return clinical validation metrics (Accuracy, Sensitivity, Specificity, F1, AUC-ROC)."""
        pass
