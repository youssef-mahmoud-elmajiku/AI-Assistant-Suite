from typing import Optional, List, Dict, Any
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field

# User Schemas
class UserBase(BaseModel):
    email: str
    full_name: str
    role: str = "doctor"
    specialization: Optional[str] = "General Medicine"
    hospital: Optional[str] = "University Hospital"

class UserCreate(UserBase):
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse

# Patient Schemas
class PatientBase(BaseModel):
    national_id: Optional[str] = None
    full_name: str
    age: int
    gender: str
    medical_history: Optional[str] = None
    phone: Optional[str] = None

class PatientCreate(PatientBase):
    pass

class PatientResponse(PatientBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True

# Lab Values Input (Liver / Jaundice)
class LiverLabInput(BaseModel):
    total_bilirubin: float = Field(..., description="mg/dL (Normal: 0.2 - 1.2)")
    direct_bilirubin: float = Field(..., description="mg/dL (Normal: 0.0 - 0.4)")
    alkaline_phosphatase: float = Field(..., description="IU/L (Normal: 44 - 147)")
    alt_sgpt: float = Field(..., description="IU/L (Normal: 7 - 56)")
    ast_sgot: float = Field(..., description="IU/L (Normal: 10 - 40)")
    total_protein: float = Field(..., description="g/dL (Normal: 6.0 - 8.3)")
    albumin: float = Field(..., description="g/dL (Normal: 3.5 - 5.0)")
    ag_ratio: Optional[float] = Field(None, description="Albumin/Globulin Ratio (Normal: 1.1 - 2.5)")

# Cardiac Clinical Input
class HeartClinicalInput(BaseModel):
    age: int = 55
    gender: int = Field(1, description="1: Male, 0: Female")
    chest_pain_type: int = Field(1, description="0: Typical Angina, 1: Atypical, 2: Non-anginal, 3: Asymptomatic")
    resting_bp: int = Field(130, description="Resting Blood Pressure (mm Hg)")
    cholesterol: int = Field(240, description="Serum Cholestoral in mg/dl")
    fasting_blood_sugar: int = Field(0, description="> 120 mg/dl (1: True, 0: False)")
    resting_ecg: int = Field(1, description="0: Normal, 1: ST-T abnormality, 2: LV hypertrophy")
    max_heart_rate: int = Field(150, description="Maximum heart rate achieved")
    exercise_angina: int = Field(0, description="1: Yes, 0: No")
    oldpeak: float = Field(1.2, description="ST depression induced by exercise")
    st_slope: int = Field(1, description="Slope of the peak exercise ST segment (0, 1, 2)")
    major_vessels: int = Field(0, description="Number of major vessels (0-3) colored by flourosopy")
    thal: int = Field(2, description="1: Normal, 2: Fixed defect, 3: Reversable defect")

# Diagnostic Case Schemas
class DiagnosticCaseReview(BaseModel):
    doctor_approved: bool
    doctor_diagnosis: str
    doctor_notes: Optional[str] = None

class DiagnosticCaseResponse(BaseModel):
    id: int
    case_number: str
    patient_id: int
    doctor_id: Optional[int] = None
    modality: str
    status: str
    original_file_path: Optional[str] = None
    gradcam_file_path: Optional[str] = None
    pdf_report_path: Optional[str] = None
    input_data_json: Optional[str] = None
    ai_prediction: Optional[str] = None
    confidence_score: Optional[float] = None
    ai_details_json: Optional[str] = None
    doctor_approved: bool
    doctor_diagnosis: Optional[str] = None
    doctor_notes: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    created_at: datetime
    patient: Optional[PatientResponse] = None

    class Config:
        from_attributes = True

# AI Inference Standard Output Schema
class AIAnalysisResult(BaseModel):
    modality: str
    prediction_label: str
    prediction_label_ar: str
    confidence_score: float
    risk_level: str  # Low, Moderate, High, Critical
    findings: List[str]
    findings_ar: List[str]
    gradcam_available: bool = False
    gradcam_image_url: Optional[str] = None
    metrics_breakdown: Dict[str, Any] = {}
    recommendations_ar: List[str]
    recommendations_en: List[str]
    disclaimer: str
