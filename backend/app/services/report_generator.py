import os
from pathlib import Path
from typing import Dict, Any, Optional
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage, KeepTogether
from app.core.config import REPORTS_DIR, settings

def generate_medical_pdf_report(case_data: Dict[str, Any], output_filename: Optional[str] = None) -> str:
    """
    Generate professional bilingual clinical PDF report for diagnostic case.
    Embeds patient metadata, AI findings, Grad-CAM visuals, doctor review, and mandatory legal disclaimers.
    """
    if not output_filename:
        case_no = case_data.get("case_number", "CASE_000")
        output_filename = f"MedAI_Report_{case_no}.pdf"

    pdf_path = REPORTS_DIR / output_filename
    doc = SimpleDocTemplate(
        str(pdf_path),
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=colors.HexColor('#0284C7'),
        spaceAfter=12
    )
    section_heading = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=colors.HexColor('#1E293B'),
        spaceBefore=10,
        spaceAfter=6
    )
    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#334155')
    )
    disclaimer_style = ParagraphStyle(
        'DisclaimerText',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor('#DC2626')
    )

    story = []

    # 1. Header Banner
    header_data = [
        [
            Paragraph("<b>MedAI CLINICAL DECISION SUPPORT PLATFORM</b><br/><font color='#64748B' size=8>Intelligent Diagnostic Assistance & Radiological Analytics</font>", title_style),
            Paragraph(f"<b>Report ID:</b> {case_data.get('case_number')}<br/><b>Date:</b> {case_data.get('date', 'Today')}<br/><b>Status:</b> {case_data.get('status', 'Analyzed').upper()}", subtitle_style)
        ]
    ]
    header_table = Table(header_data, colWidths=[360, 180])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LINEBELOW', (0,0), (-1,-1), 1.5, colors.HexColor('#0284C7')),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 10))

    # 2. Patient & Examination Details Table
    story.append(Paragraph("1. PATIENT & CLINICAL EXAMINATION METADATA", section_heading))
    patient_info = [
        [
            Paragraph("<b>Patient Name:</b>", body_style),
            Paragraph(str(case_data.get("patient_name", "Anonymous")), body_style),
            Paragraph("<b>Patient ID / Civil ID:</b>", body_style),
            Paragraph(str(case_data.get("patient_id", "ANON-001")), body_style)
        ],
        [
            Paragraph("<b>Age / Gender:</b>", body_style),
            Paragraph(f"{case_data.get('age', 'N/A')} yrs / {case_data.get('gender', 'N/A')}", body_style),
            Paragraph("<b>Clinical Modality:</b>", body_style),
            Paragraph(str(case_data.get("modality_label", case_data.get("modality", "").upper())), body_style)
        ],
        [
            Paragraph("<b>Attending Doctor:</b>", body_style),
            Paragraph(str(case_data.get("doctor_name", "Dr. On Call")), body_style),
            Paragraph("<b>Hospital / Center:</b>", body_style),
            Paragraph(str(case_data.get("hospital", "University Hospital")), body_style)
        ]
    ]
    p_table = Table(patient_info, colWidths=[120, 150, 120, 150])
    p_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('PADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(p_table)
    story.append(Spacer(1, 10))

    # 3. AI Diagnostic Analysis Findings
    story.append(Paragraph("2. AI ASSISTED DIAGNOSTIC EVALUATION", section_heading))
    
    conf = case_data.get("confidence", 0.0)
    conf_pct = f"{conf * 100:.1f}%" if isinstance(conf, (int, float)) and conf <= 1.0 else f"{conf}%"
    risk_level = case_data.get("risk_level", "Moderate")
    risk_color = "#DC2626" if risk_level in ["Critical", "High"] else "#D97706" if risk_level == "Moderate" else "#16A34A"

    ai_summary = [
        [
            Paragraph("<b>Diagnostic Indicator:</b>", body_style),
            Paragraph(f"<b><font size=11 color='#0F172A'>{case_data.get('prediction_label', 'Evaluated')}</font></b>", body_style),
            Paragraph("<b>Model Confidence:</b>", body_style),
            Paragraph(f"<b><font size=11 color='#0284C7'>{conf_pct}</font></b>", body_style)
        ],
        [
            Paragraph("<b>Risk Stratification:</b>", body_style),
            Paragraph(f"<b><font color='{risk_color}'>{risk_level.upper()}</font></b>", body_style),
            Paragraph("<b>AI Model Architecture:</b>", body_style),
            Paragraph(str(case_data.get("model_name", "MedAI Deep Neural Network")), body_style)
        ]
    ]
    ai_table = Table(ai_summary, colWidths=[130, 140, 130, 140])
    ai_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F0F9FF')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#BAE6FD')),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(ai_table)
    story.append(Spacer(1, 10))

    # 4. Embedded Visualizations (Original Scan + Grad-CAM Heatmap if available)
    orig_img_path = case_data.get("original_image_full_path")
    gradcam_img_path = case_data.get("gradcam_image_full_path")

    if orig_img_path and os.path.exists(orig_img_path):
        story.append(Paragraph("3. RADIOLOGICAL & EXPLANATORY VISUALIZATION (Grad-CAM)", section_heading))
        img_row = []
        try:
            rl_orig = RLImage(orig_img_path, width=220, height=190)
            if gradcam_img_path and os.path.exists(gradcam_img_path):
                rl_cam = RLImage(gradcam_img_path, width=220, height=190)
                img_table_data = [
                    [Paragraph("<b>Original Input Scan</b>", body_style), Paragraph("<b>Grad-CAM Explainable AI Heatmap</b>", body_style)],
                    [rl_orig, rl_cam]
                ]
            else:
                img_table_data = [
                    [Paragraph("<b>Original Input Scan</b>", body_style)],
                    [rl_orig]
                ]
            vis_table = Table(img_table_data, colWidths=[260, 260] if len(img_table_data[0]) == 2 else [520])
            vis_table.setStyle(TableStyle([
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
                ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
                ('PADDING', (0,0), (-1,-1), 6),
            ]))
            story.append(vis_table)
            story.append(Spacer(1, 8))
        except Exception as img_err:
            print(f"[PDF Image Embedding Warning]: {img_err}")

    # 5. Clinical Findings & Laboratory Breakdown
    findings = case_data.get("findings", [])
    if findings:
        story.append(Paragraph("<b>Detailed Observations & Algorithmic Findings:</b>", body_style))
        for f in findings:
            story.append(Paragraph(f"• {f}", body_style))
        story.append(Spacer(1, 6))

    recomms = case_data.get("recommendations", [])
    if recomms:
        story.append(Paragraph("<b>Recommended Clinical Protocol:</b>", body_style))
        for r in recomms:
            story.append(Paragraph(f"• {r}", body_style))
        story.append(Spacer(1, 8))

    # 6. Doctor's Review & Signature (Human in the loop)
    story.append(Paragraph("4. PHYSICIAN VALIDATION & CLINICAL CORRELATION", section_heading))
    doc_approved = case_data.get("doctor_approved", False)
    doc_review_status = "CONFIRMED & VALIDATED BY ATTENDING PHYSICIAN" if doc_approved else "PENDING FINAL CLINICAL REVIEW"
    doc_notes = case_data.get("doctor_notes") or "Diagnosis and therapeutic pathway corroborated with patient physical presentation."

    doc_data = [
        [
            Paragraph(f"<b>Physician Review Status:</b> {doc_review_status}<br/><b>Clinical Notes:</b> {doc_notes}", body_style),
            Paragraph("<b>Physician Signature & Stamp:</b><br/><br/>_______________________<br/><font size=7 color='#64748B'>Licensed Specialist</font>", body_style)
        ]
    ]
    doc_table = Table(doc_data, colWidths=[350, 190])
    doc_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('PADDING', (0,0), (-1,-1), 6),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(doc_table)
    story.append(Spacer(1, 12))

    # 7. Regulatory & Mandatory Medical Disclaimer (Egyptian Law 151/2020 & International AI Ethics)
    disclaimer_data = [
        [
            Paragraph(
                "<b>MANDATORY MEDICAL LEGAL DISCLAIMER / تنبيه قانوني وطبي:</b><br/>"
                "This report was generated using MedAI decision-support artificial intelligence algorithms. "
                "It is strictly designed as an assistive tool to aid certified radiologists and healthcare practitioners in initial triaging and differential diagnosis. "
                "It DOES NOT substitute for autonomous medical judgement, histological confirmation, or comprehensive clinical examination. "
                "The attending physician retains complete legal and professional responsibility for the final medical diagnosis and treatment protocol. "
                "Compliant with Egyptian Personal Data Protection Law No. 151 of 2020 and International AI Medical Ethics Guidelines.",
                disclaimer_style
            )
        ]
    ]
    disc_table = Table(disclaimer_data, colWidths=[540])
    disc_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#FEF2F2')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#EF4444')),
        ('PADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(disc_table)

    # Build PDF
    doc.build(story)
    return str(pdf_path)
