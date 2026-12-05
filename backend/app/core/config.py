import os
from pathlib import Path
from pydantic import BaseModel

BASE_DIR = Path(__file__).resolve().parent.parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"
HEATMAP_DIR = BASE_DIR / "uploads" / "heatmaps"
REPORTS_DIR = BASE_DIR / "uploads" / "reports"
MODELS_DIR = BASE_DIR / "models_storage"

for d in [UPLOAD_DIR, HEATMAP_DIR, REPORTS_DIR, MODELS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

class Settings(BaseModel):
    PROJECT_NAME: str = "MedAI - Smart Medical Diagnostics Platform"
    PROJECT_DESCRIPTION: str = "منصة طبية ذكية لدعم القرار الطبي لقراءة الأشعة والتحاليل بالذكاء الاصطناعي مع Grad-CAM"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "medai_super_secret_jwt_key_2026_clinical_secure_token")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 1 day
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'medical_ai.db'}")
    
    # Compliance & Legal
    MEDICAL_DISCLAIMER_AR: str = (
        "تنبيه طبي: هذه المنصة أداة مساعدة لاتخاذ القرار الطبي بالذكاء الاصطناعي "
        "ولا تُغني عن التقييم الإكلينيكي للطبيب المختص. القرار النهائي يعود للطبيب المعالج دائماً."
    )
    MEDICAL_DISCLAIMER_EN: str = (
        "Medical Disclaimer: This AI-powered platform is a diagnostic decision-support tool "
        "and does not replace clinical evaluation by a certified physician. The final decision rests with the doctor."
    )

settings = Settings()
