import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import DiagnosticCase, Patient, User, AuditLog
from app.schemas.schemas import DiagnosticCaseResponse, DiagnosticCaseReview, AIAnalysisResult
from app.api.deps import get_current_user
from app.services.ai.model_registry import registry
from app.services.report_generator import generate_medical_pdf_report
from app.core.config import UPLOAD_DIR, BASE_DIR

router = APIRouter(prefix="/cases", tags=["Diagnostic Cases"])

@router.get("/", response_model=List[DiagnosticCaseResponse])
def list_cases(
    modality: Optional[str] = None,
    patient_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    query = db.query(DiagnosticCase)
    if modality:
        query = query.filter(DiagnosticCase.modality == modality)
    if patient_id:
        query = query.filter(DiagnosticCase.patient_id == patient_id)
    return query.order_by(DiagnosticCase.created_at.desc()).offset(skip).limit(limit).all()

@router.get("/{case_id}", response_model=DiagnosticCaseResponse)
def get_case(case_id: int, db: Session = Depends(get_db)):
    case = db.query(DiagnosticCase).filter(DiagnosticCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")
    return case

@router.post("/analyze")
async def analyze_and_create_case(
    patient_id: int = Form(...),
    modality: str = Form(...),
    file: Optional[UploadFile] = File(None),
    input_data_json: Optional[str] = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Core AI diagnostic orchestration:
    1. Validates patient & modality
    2. Stores uploaded DICOM/Image or JSON lab data
    3. Runs AI model inference via ModelRegistry
    4. Generates Grad-CAM visual explanation if radiological image
    5. Saves Case & Audit Log
    6. Automatically compiles official Medical PDF Report
    """
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    model = registry.get_model(modality)
    if not model:
        raise HTTPException(status_code=400, detail=f"Diagnostic model for modality '{modality}' is not registered.")

    case_number = f"CAS-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
    saved_file_path = None
    gradcam_path = None

    # Handle image upload
    if file and file.filename:
        file_ext = Path(file.filename).suffix or ".png"
        saved_filename = f"{case_number}_input{file_ext}"
        saved_file_path = UPLOAD_DIR / saved_filename
        with open(saved_file_path, "wb") as f:
            content = await file.read()
            f.write(content)

    # Parse input data
    input_data = {}
    if input_data_json:
        try:
            input_data = json.loads(input_data_json)
        except Exception:
            input_data = {}

    # Run AI inference
    try:
        if modality in ["brain_mri", "skin_burns"]:
            if not saved_file_path:
                # If no file uploaded, fallback to sample placeholder image
                from PIL import Image
                sample_name = f"{case_number}_synthetic.png"
                saved_file_path = UPLOAD_DIR / sample_name
                img = Image.new("RGB", (256, 256), color=(40, 40, 45))
                img.save(saved_file_path)

            ai_result: AIAnalysisResult = model.predict(str(saved_file_path))
            gradcam_path = ai_result.gradcam_image_url
        else:
            # Lab or ECG tabular data
            ai_result: AIAnalysisResult = model.predict(input_data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI model inference failed: {str(e)}")

    # Create Case Record
    db_case = DiagnosticCase(
        case_number=case_number,
        patient_id=patient.id,
        doctor_id=current_user.id,
        modality=modality,
        status="analyzed",
        original_file_path=f"/uploads/{Path(saved_file_path).name}" if saved_file_path else None,
        gradcam_file_path=gradcam_path,
        input_data_json=json.dumps(input_data),
        ai_prediction=ai_result.prediction_label_ar,
        confidence_score=ai_result.confidence_score,
        ai_details_json=json.dumps(ai_result.dict(), ensure_ascii=False)
    )
    db.add(db_case)
    db.commit()
    db.refresh(db_case)

    # Generate initial PDF report
    pdf_case_payload = {
        "case_number": case_number,
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "patient_name": patient.full_name,
        "patient_id": patient.national_id or f"PID-{patient.id:04d}",
        "age": patient.age,
        "gender": patient.gender,
        "modality": modality,
        "modality_label": model.name,
        "doctor_name": current_user.full_name,
        "hospital": current_user.hospital,
        "prediction_label": ai_result.prediction_label_ar,
        "confidence": ai_result.confidence_score,
        "risk_level": ai_result.risk_level,
        "model_name": model.name,
        "original_image_full_path": str(saved_file_path) if saved_file_path else None,
        "gradcam_image_full_path": str(BASE_DIR / gradcam_path.lstrip("/")) if gradcam_path else None,
        "findings": ai_result.findings,
        "recommendations": ai_result.recommendations_en,
        "doctor_approved": False,
        "status": "Analyzed"
    }

    try:
        report_file = generate_medical_pdf_report(pdf_case_payload, output_filename=f"Report_{case_number}.pdf")
        db_case.pdf_report_path = f"/uploads/reports/Report_{case_number}.pdf"
        db.commit()
    except Exception as pdf_err:
        print(f"[PDF Gen Error]: {pdf_err}")

    # Audit Log
    audit = AuditLog(
        user_id=current_user.id,
        action="AI_ANALYSIS_EXECUTED",
        case_id=db_case.id,
        details=f"Modality: {modality}, Prediction: {ai_result.prediction_label}, Confidence: {ai_result.confidence_score}"
    )
    db.add(audit)
    db.commit()

    return {
        "case": db_case,
        "ai_result": ai_result,
        "pdf_download_url": f"/api/v1/cases/{db_case.id}/pdf"
    }

@router.post("/{case_id}/review", response_model=DiagnosticCaseResponse)
def review_case(
    case_id: int,
    review_data: DiagnosticCaseReview,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    case = db.query(DiagnosticCase).filter(DiagnosticCase.id == case_id).first()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    case.doctor_approved = review_data.doctor_approved
    case.doctor_diagnosis = review_data.doctor_diagnosis
    case.doctor_notes = review_data.doctor_notes
    case.status = "approved" if review_data.doctor_approved else "modified"
    case.reviewed_at = datetime.utcnow()
    case.doctor_id = current_user.id

    # Regenerate updated PDF report reflecting physician sign-off
    patient = case.patient
    ai_details = json.loads(case.ai_details_json) if case.ai_details_json else {}

    orig_full = None
    if case.original_file_path:
        orig_full = str(BASE_DIR / case.original_file_path.lstrip("/"))
    cam_full = None
    if case.gradcam_file_path:
        cam_full = str(BASE_DIR / case.gradcam_file_path.lstrip("/"))

    pdf_case_payload = {
        "case_number": case.case_number,
        "date": case.created_at.strftime("%Y-%m-%d %H:%M"),
        "patient_name": patient.full_name,
        "patient_id": patient.national_id or f"PID-{patient.id:04d}",
        "age": patient.age,
        "gender": patient.gender,
        "modality": case.modality,
        "doctor_name": current_user.full_name,
        "hospital": current_user.hospital,
        "prediction_label": case.doctor_diagnosis or case.ai_prediction,
        "confidence": case.confidence_score or 0.0,
        "risk_level": ai_details.get("risk_level", "Evaluated"),
        "model_name": "MedAI Unified Engine",
        "original_image_full_path": orig_full,
        "gradcam_image_full_path": cam_full,
        "findings": ai_details.get("findings", []),
        "recommendations": ai_details.get("recommendations_en", []),
        "doctor_approved": case.doctor_approved,
        "doctor_notes": case.doctor_notes,
        "status": case.status
    }

    try:
        generate_medical_pdf_report(pdf_case_payload, output_filename=f"Report_{case.case_number}.pdf")
    except Exception as e:
        print(f"[PDF Regen Error]: {e}")

    # Audit log
    audit = AuditLog(
        user_id=current_user.id,
        action="DOCTOR_REVIEW_SUBMITTED",
        case_id=case.id,
        details=f"Doctor Approved: {case.doctor_approved}, Diagnosis: {case.doctor_diagnosis}"
    )
    db.add(audit)
    db.commit()
    db.refresh(case)
    return case

@router.get("/{case_id}/pdf")
def download_pdf_report(case_id: int, db: Session = Depends(get_db)):
    case = db.query(DiagnosticCase).filter(DiagnosticCase.id == case_id).first()
    if not case or not case.pdf_report_path:
        raise HTTPException(status_code=404, detail="Report not found for this case")
    
    file_path = BASE_DIR / case.pdf_report_path.lstrip("/")
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="PDF report file does not exist on disk")
        
    return FileResponse(
        path=file_path,
        filename=f"MedAI_Report_{case.case_number}.pdf",
        media_type="application/pdf"
    )
