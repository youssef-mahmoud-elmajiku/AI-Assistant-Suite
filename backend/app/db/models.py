import datetime
from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.db.database import Base

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), default="doctor")  # doctor, radiologist, admin
    specialization = Column(String(100), default="General Medicine")
    hospital = Column(String(200), default="University Hospital")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    cases = relationship("DiagnosticCase", back_populates="doctor")
    audit_logs = relationship("AuditLog", back_populates="user")


class Patient(Base):
    __tablename__ = "patients"

    id = Column(Integer, primary_key=True, index=True)
    national_id = Column(String(50), unique=True, index=True, nullable=True)
    full_name = Column(String(255), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(20), nullable=False)  # Male, Female
    medical_history = Column(Text, nullable=True)
    phone = Column(String(50), nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    cases = relationship("DiagnosticCase", back_populates="patient")


class DiagnosticCase(Base):
    __tablename__ = "diagnostic_cases"

    id = Column(Integer, primary_key=True, index=True)
    case_number = Column(String(50), unique=True, index=True, nullable=False)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    modality = Column(String(50), nullable=False)  # brain_mri, heart_ecg, liver_lab, skin_burns
    status = Column(String(50), default="analyzed")  # pending, analyzed, approved, rejected
    
    # Files
    original_file_path = Column(String(500), nullable=True)
    gradcam_file_path = Column(String(500), nullable=True)
    pdf_report_path = Column(String(500), nullable=True)
    
    # Input data (for lab forms or metadata)
    input_data_json = Column(Text, nullable=True)
    
    # AI Results
    ai_prediction = Column(String(100), nullable=True)
    confidence_score = Column(Float, nullable=True)
    ai_details_json = Column(Text, nullable=True)
    
    # Doctor Review (Human in the loop)
    doctor_approved = Column(Boolean, default=False)
    doctor_diagnosis = Column(String(255), nullable=True)
    doctor_notes = Column(Text, nullable=True)
    reviewed_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    patient = relationship("Patient", back_populates="cases")
    doctor = relationship("User", back_populates="cases")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    case_id = Column(Integer, nullable=True)
    details = Column(Text, nullable=True)
    ip_address = Column(String(50), nullable=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow)

    user = relationship("User", back_populates="audit_logs")
