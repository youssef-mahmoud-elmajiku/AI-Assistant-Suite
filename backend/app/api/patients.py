from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import Patient, User
from app.schemas.schemas import PatientCreate, PatientResponse
from app.api.deps import get_current_user

router = APIRouter(prefix="/patients", tags=["Patients"])

@router.get("/", response_model=List[PatientResponse])
def get_patients(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    patients = db.query(Patient).offset(skip).limit(limit).all()
    if not patients:
        # Seed initial sample patients
        sample_patients = [
            Patient(full_name="محمود عبد الرحمن السيد", age=46, gender="Male", phone="01012345678", medical_history="ارتفاع ضغط الدم المزمن، صداع مستمر متكرر"),
            Patient(full_name="فاطمة حسن إبراهيم", age=34, gender="Female", phone="01187654321", medical_history="اصفرار بياض العين، إرهاق عام، آلام في الربع العلوي الأيمن"),
            Patient(full_name="خالد علي منصور", age=58, gender="Male", phone="01233445566", medical_history="ألم في الصدر مع المجهود، مدخن، تاريخ عائلي لجلطات القلب"),
            Patient(full_name="سارة كمال مصطفى", age=28, gender="Female", phone="01099887766", medical_history="حرق بالماء الساخن في الساعد الأيمن منذ ساعتين")
        ]
        db.add_all(sample_patients)
        db.commit()
        patients = db.query(Patient).all()
    return patients

@router.post("/", response_model=PatientResponse)
def create_patient(patient_in: PatientCreate, db: Session = Depends(get_db)):
    patient = Patient(**patient_in.dict())
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return patient

@router.get("/{patient_id}", response_model=PatientResponse)
def get_patient(patient_id: int, db: Session = Depends(get_db)):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient
