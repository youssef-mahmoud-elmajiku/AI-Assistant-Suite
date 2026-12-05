import os
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings, UPLOAD_DIR
from app.db.database import Base, engine, SessionLocal
from app.db.models import User, Patient
from app.core.security import get_password_hash
import app.services.ai  # Auto-registers models

# API Routers
from app.api.auth import router as auth_router
from app.api.patients import router as patients_router
from app.api.cases import router as cases_router
from app.api.models_info import router as models_router
from app.api.batch import router as batch_router

# Initialize Database Tables
Base.metadata.create_all(bind=engine)

# Seed initial admin & doctor if not exists
def seed_initial_data():
    db = SessionLocal()
    try:
        doctor = db.query(User).filter(User.email == "doctor@medai.org").first()
        if not doctor:
            doctor = User(
                email="doctor@medai.org",
                full_name="د. أحمد مصطفى الشناوي (استشاري أشعة تشخيصية)",
                hashed_password=get_password_hash("doctor123"),
                role="doctor",
                specialization="أشعة تشخيصية ورنين مغناطيسي وتصوير عصبي",
                hospital="مستشفى القصر العيني - جامعة القاهرة"
            )
            db.add(doctor)
            db.commit()
            print("[Seed] Created default consultant doctor: doctor@medai.org (pass: doctor123)")

        # Check sample patients
        if db.query(Patient).count() == 0:
            sample_patients = [
                Patient(full_name="محمود عبد الرحمن السيد", age=46, gender="Male", phone="01012345678", medical_history="صداع مزمن مستمر واضطراب في الرؤية"),
                Patient(full_name="فاطمة حسن إبراهيم", age=34, gender="Female", phone="01187654321", medical_history="يرقان، اصفرار العينين، آلام في الربع العلوي الأيمن"),
                Patient(full_name="خالد علي منصور", age=58, gender="Male", phone="01233445566", medical_history="ألم صدري مع المجهود، ارتفاع ضغط الدم، سكري"),
                Patient(full_name="سارة كمال مصطفى", age=28, gender="Female", phone="01099887766", medical_history="إصابة حرارية سطحية بالماء المغلي")
            ]
            db.add_all(sample_patients)
            db.commit()
            print("[Seed] Seeded 4 initial clinical demo patients.")
    except Exception as e:
        print(f"[Seed Error]: {e}")
    finally:
        db.close()

seed_initial_data()

app = FastAPI(
    title=settings.PROJECT_NAME,
    description=settings.PROJECT_DESCRIPTION,
    version=settings.VERSION,
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Policy (Permissive for Web, Desktop, and Mobile clients)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static file directories for image and PDF downloads
app.mount("/uploads", StaticFiles(directory=str(UPLOAD_DIR)), name="uploads")

# Include API v1 Routers
api_prefix = settings.API_V1_STR
app.include_router(auth_router, prefix=api_prefix)
app.include_router(patients_router, prefix=api_prefix)
app.include_router(cases_router, prefix=api_prefix)
app.include_router(models_router, prefix=api_prefix)
app.include_router(batch_router, prefix=api_prefix)

@app.get("/")
def root():
    return {
        "platform": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "online",
        "endpoints": {
            "docs": "/docs",
            "models_info": f"{settings.API_V1_STR}/models",
            "cases": f"{settings.API_V1_STR}/cases",
            "patients": f"{settings.API_V1_STR}/patients"
        },
        "disclaimer": settings.MEDICAL_DISCLAIMER_AR
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "medai-backend"}
