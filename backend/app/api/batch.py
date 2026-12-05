import os
import uuid
from typing import List, Optional
from pathlib import Path
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.db.models import User, Patient, DiagnosticCase, AuditLog
from app.api.deps import get_current_user
from app.services.ai.model_registry import registry
from app.core.config import UPLOAD_DIR

router = APIRouter(prefix="/batch", tags=["Desktop Batch Processing"])

@router.post("/process-scans")
async def process_batch_scans(
    modality: str = Form("brain_mri"),
    files: List[UploadFile] = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    High-throughput batch endpoint designed for Radiology Units and Desktop Client.
    Processes multiple DICOM or image scans simultaneously.
    """
    model = registry.get_model(modality)
    if not model:
        raise HTTPException(status_code=400, detail=f"Modality '{modality}' not recognized.")

    # Find or create a default batch patient
    batch_patient = db.query(Patient).filter(Patient.full_name == "حالات الأشعة الدفعية (Batch Patient)").first()
    if not batch_patient:
        batch_patient = Patient(
            full_name="حالات الأشعة الدفعية (Batch Patient)",
            age=40,
            gender="Unspecified",
            medical_history="Batch PACS / DICOM ingestion"
        )
        db.add(batch_patient)
        db.commit()
        db.refresh(batch_patient)

    results = []
    for upload in files:
        case_no = f"BAT-{uuid.uuid4().hex[:8].upper()}"
        ext = Path(upload.filename).suffix or ".png"
        saved_path = UPLOAD_DIR / f"{case_no}{ext}"

        with open(saved_path, "wb") as f:
            content = await upload.read()
            f.write(content)

        try:
            ai_res = model.predict(str(saved_path))
            gradcam_url = ai_res.gradcam_image_url
            
            case = DiagnosticCase(
                case_number=case_no,
                patient_id=batch_patient.id,
                doctor_id=current_user.id,
                modality=modality,
                status="analyzed",
                original_file_path=f"/uploads/{saved_path.name}",
                gradcam_file_path=gradcam_url,
                ai_prediction=ai_res.prediction_label_ar,
                confidence_score=ai_res.confidence_score
            )
            db.add(case)
            db.commit()
            db.refresh(case)

            results.append({
                "filename": upload.filename,
                "case_id": case.id,
                "case_number": case_no,
                "prediction": ai_res.prediction_label_ar,
                "confidence": ai_res.confidence_score,
                "risk_level": ai_res.risk_level,
                "gradcam_url": gradcam_url,
                "status": "success"
            })
        except Exception as err:
            results.append({
                "filename": upload.filename,
                "status": "failed",
                "error": str(err)
            })

    # Audit log
    audit = AuditLog(
        user_id=current_user.id,
        action="BATCH_PROCESSING_EXECUTED",
        details=f"Processed {len(files)} scans for modality {modality}"
    )
    db.add(audit)
    db.commit()

    return {
        "total_processed": len(files),
        "successful": len([r for r in results if r.get("status") == "success"]),
        "results": results
    }
