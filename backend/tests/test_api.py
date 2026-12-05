import os
import pytest
from PIL import Image
from fastapi.testclient import TestClient
from app.main import app
from app.services.ai.model_registry import registry
from app.services.report_generator import generate_medical_pdf_report

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

def test_models_registered():
    models = registry.list_models()
    modalities = [m["modality"] for m in models]
    assert "brain_mri" in modalities
    assert "heart_ecg" in modalities
    assert "liver_lab" in modalities
    assert "skin_burns" in modalities

def test_brain_mri_and_gradcam(tmp_path):
    # Create test MRI scan image
    test_img = Image.new("L", (256, 256), color=100)
    img_path = tmp_path / "test_mri.png"
    test_img.save(img_path)

    brain_model = registry.get_model("brain_mri")
    result = brain_model.predict(str(img_path))
    assert result.modality == "brain_mri"
    assert result.confidence_score > 0.0
    assert result.gradcam_available is True
    assert result.gradcam_image_url is not None

def test_liver_lab_diagnostic():
    liver_model = registry.get_model("liver_lab")
    # Test case with elevated direct bilirubin
    test_labs = {
        "total_bilirubin": 4.5,
        "direct_bilirubin": 2.8,
        "alkaline_phosphatase": 210,
        "alt_sgpt": 45,
        "ast_sgot": 50,
        "total_protein": 6.8,
        "albumin": 3.6
    }
    result = liver_model.predict(test_labs)
    assert result.modality == "liver_lab"
    assert result.prediction_label == "jaundice_cholestasis"
    assert "يرقان" in result.prediction_label_ar

def test_heart_ecg_diagnostic():
    heart_model = registry.get_model("heart_ecg")
    test_heart = {
        "age": 62, "gender": 1, "chest_pain_type": 0, "resting_bp": 155,
        "cholesterol": 270, "fasting_blood_sugar": 1, "resting_ecg": 1,
        "max_heart_rate": 130, "exercise_angina": 1, "oldpeak": 2.4,
        "st_slope": 2, "major_vessels": 2, "thal": 3
    }
    result = heart_model.predict(test_heart)
    assert result.modality == "heart_ecg"
    assert result.risk_level in ["Critical", "High"]

def test_pdf_report_generation(tmp_path):
    dummy_payload = {
        "case_number": "TEST-001",
        "date": "2026-10-05 12:00",
        "patient_name": "Test Patient",
        "patient_id": "P-999",
        "age": 45,
        "gender": "Male",
        "modality": "brain_mri",
        "modality_label": "Brain MRI",
        "doctor_name": "Dr. Test",
        "hospital": "Test Medical Center",
        "prediction_label": "Glioma Tumor Suspected",
        "confidence": 0.95,
        "risk_level": "High",
        "model_name": "NeuroScan AI",
        "findings": ["Test focal finding observed in left hemisphere"],
        "recommendations": ["Repeat scan with contrast"],
        "doctor_approved": True,
        "doctor_notes": "Clinical correlation verified",
        "status": "Approved"
    }
    pdf_path = generate_medical_pdf_report(dummy_payload, output_filename="Test_Report.pdf")
    assert os.path.exists(pdf_path)
    assert os.path.getsize(pdf_path) > 1000
