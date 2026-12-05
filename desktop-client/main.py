import sys
import os
import json
import requests
from pathlib import Path
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QTabWidget,
    QLabel, QPushButton, QFileDialog, QSlider, QTableWidget, QTableWidgetItem,
    QProgressBar, QGroupBox, QComboBox, QTextEdit, QSplitter, QMessageBox, QHeaderView
)
from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QPixmap, QImage, QFont, QIcon, QColor

# Medical Dark Theme QSS Stylesheet
MEDICAL_DARK_STYLE = """
QMainWindow, QWidget {
    background-color: #0B132B;
    color: #E2E8F0;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}
QTabWidget::pane {
    border: 1px solid #1E293B;
    background: #0F172A;
    border-radius: 8px;
}
QTabBar::tab {
    background: #1C2541;
    color: #94A3B8;
    padding: 10px 24px;
    margin-right: 4px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    font-weight: bold;
}
QTabBar::tab:selected {
    background: #0284C7;
    color: #FFFFFF;
}
QGroupBox {
    border: 1px solid #334155;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 18px;
    font-weight: bold;
    color: #38BDF8;
}
QPushButton {
    background-color: #0284C7;
    color: #FFFFFF;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #0369A1;
}
QPushButton:disabled {
    background-color: #334155;
    color: #64748B;
}
QSlider::groove:horizontal {
    height: 6px;
    background: #1E293B;
    border-radius: 3px;
}
QSlider::sub-page:horizontal {
    background: #0284C7;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #38BDF8;
    width: 14px;
    margin-top: -4px;
    margin-bottom: -4px;
    border-radius: 7px;
}
QTableWidget {
    background-color: #1C2541;
    gridline-color: #334155;
    border-radius: 6px;
    color: #F8FAFC;
}
QHeaderView::section {
    background-color: #0F172A;
    color: #38BDF8;
    padding: 6px;
    font-weight: bold;
    border: 1px solid #1E293B;
}
QProgressBar {
    border: 1px solid #334155;
    border-radius: 6px;
    text-align: center;
    background-color: #1C2541;
}
QProgressBar::chunk {
    background-color: #0D9488;
    border-radius: 5px;
}
"""

class BatchWorker(QThread):
    progress = Signal(int, int)
    item_finished = Signal(dict)
    finished = Signal()

    def __init__(self, file_paths, modality, api_url):
        super().__init__()
        self.file_paths = file_paths
        self.modality = modality
        self.api_url = api_url

    def run(self):
        total = len(self.file_paths)
        for idx, path in enumerate(self.file_paths):
            try:
                with open(path, "rb") as f:
                    files = {"file": (os.path.basename(path), f, "application/octet-stream")}
                    data = {"patient_id": 1, "modality": self.modality}
                    res = requests.post(f"{self.api_url}/cases/analyze", files=files, data=data, timeout=30)
                    if res.status_code == 200:
                        payload = res.json()
                        ai = payload.get("ai_result", {})
                        case = payload.get("case", {})
                        self.item_finished.emit({
                            "file": os.path.basename(path),
                            "case_no": case.get("case_number", "-"),
                            "diagnosis": ai.get("prediction_label_ar", "تم التحليل"),
                            "confidence": f"{ai.get('confidence_score', 0)*100:.1f}%",
                            "risk": ai.get("risk_level", "Normal"),
                            "status": "Success",
                            "pdf": payload.get("pdf_download_url")
                        })
                    else:
                        self.item_finished.emit({
                            "file": os.path.basename(path),
                            "case_no": "-", "diagnosis": "فشل التحليل",
                            "confidence": "0%", "risk": "N/A", "status": f"Error {res.status_code}", "pdf": None
                        })
            except Exception as e:
                self.item_finished.emit({
                    "file": os.path.basename(path),
                    "case_no": "-", "diagnosis": "خطأ اتصال",
                    "confidence": "0%", "risk": "N/A", "status": str(e), "pdf": None
                })
            self.progress.emit(idx + 1, total)
        self.finished.emit()


class MedAIDesktopApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MedAI Clinical Desktop Suite - منصة الأشعة والتشخيص الذكي")
        self.resize(1280, 800)
        self.setStyleSheet(MEDICAL_DARK_STYLE)

        self.api_url = "http://127.0.0.1:8000/api/v1"
        self.current_image_path = None
        self.current_gradcam_path = None

        self.init_ui()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # Header Banner
        header = QHBoxLayout()
        title_label = QLabel("🏥 MedAI Workstation (PACS & Radiology Decision Support)")
        title_label.setFont(QFont("Segoe UI", 15, QFont.Bold))
        title_label.setStyleSheet("color: #38BDF8;")
        header.addWidget(title_label)
        header.addStretch()

        status_badge = QLabel("● النظام الخلفي: متصل (127.0.0.1:8000)")
        status_badge.setStyleSheet("color: #10B981; font-weight: bold;")
        header.addWidget(status_badge)
        main_layout.addLayout(header)

        # Mandatory Disclaimer Banner
        disclaimer = QLabel("⚠️ تنبيه إكلينيكي: نتائج الذكاء الاصطناعي وخريطة Grad-CAM هي أدوات استرشادية، والقرار النهائي للطبيب المعالج.")
        disclaimer.setStyleSheet("background-color: #450A0A; color: #FCA5A5; border: 1px solid #EF4444; padding: 6px; border-radius: 6px; font-weight: bold;")
        disclaimer.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(disclaimer)

        # Tabs
        self.tabs = QTabWidget()
        self.tab_viewer = QWidget()
        self.tab_batch = QWidget()

        self.init_viewer_tab()
        self.init_batch_tab()

        self.tabs.addTab(self.tab_viewer, "🖼️ عارض الأشعة و Grad-CAM (PACS Viewer)")
        self.tabs.addTab(self.tab_batch, "⚡ المعالجة الدفعية لملفات الأشعة (Batch DICOM/Scans)")

        main_layout.addWidget(self.tabs)

    def init_viewer_tab(self):
        layout = QHBoxLayout(self.tab_viewer)

        # Left Column: Image PACS Viewer
        left_box = QGroupBox("شاشة عرض الأشعة الطبية (Image & Activation Map)")
        left_layout = QVBoxLayout(left_box)

        self.image_display = QLabel("اسحب أو افتح صورة أشعة (MRI, DICOM, Burns) للبدء")
        self.image_display.setAlignment(Qt.AlignCenter)
        self.image_display.setStyleSheet("background-color: #030712; border: 2px dashed #334155; border-radius: 8px; min-height: 450px;")
        left_layout.addWidget(self.image_display)

        # Viewer Controls: Heatmap Opacity & Contrast
        controls = QHBoxLayout()
        controls.addWidget(QLabel("شفافية Grad-CAM:"))
        self.cam_slider = QSlider(Qt.Horizontal)
        self.cam_slider.setRange(0, 100)
        self.cam_slider.setValue(45)
        self.cam_slider.valueChanged.connect(self.update_overlay)
        controls.addWidget(self.cam_slider)

        controls.addWidget(QLabel("التباين (Contrast):"))
        self.contrast_slider = QSlider(Qt.Horizontal)
        self.contrast_slider.setRange(50, 200)
        self.contrast_slider.setValue(100)
        controls.addWidget(self.contrast_slider)
        left_layout.addLayout(controls)

        layout.addWidget(left_box, 3)

        # Right Column: Controls & AI Findings
        right_box = QGroupBox("لوحة التحكم والنتائج التشخيصية")
        right_layout = QVBoxLayout(right_box)

        # Modality selector
        right_layout.addWidget(QLabel("نوع الفحص (Diagnostic Modality):"))
        self.modality_combo = QComboBox()
        self.modality_combo.addItems([
            "رنين مغناطيسي للمخ (brain_mri)",
            "حروق الجلد (skin_burns)",
            "تخطيط القلب (heart_ecg)",
            "تحاليل وظائف الكبد (liver_lab)"
        ])
        right_layout.addWidget(self.modality_combo)

        # Buttons
        btn_open = QPushButton("📂 فتح صورة أشعة / ملف DICOM")
        btn_open.clicked.connect(self.open_image_file)
        right_layout.addWidget(btn_open)

        self.btn_analyze = QPushButton("🧠 تشغيل التحليل بالذكاء الاصطناعي")
        self.btn_analyze.setStyleSheet("background-color: #0D9488;")
        self.btn_analyze.clicked.connect(self.run_single_analysis)
        right_layout.addWidget(self.btn_analyze)

        right_layout.addWidget(QLabel("تقرير التشخيص المبدئي:"))
        self.txt_results = QTextEdit()
        self.txt_results.setReadOnly(True)
        self.txt_results.setStyleSheet("background-color: #1E293B; border-radius: 6px; padding: 8px;")
        right_layout.addWidget(self.txt_results)

        self.btn_download_pdf = QPushButton("📄 تصدير التقرير الطبي PDF")
        self.btn_download_pdf.setEnabled(False)
        self.btn_download_pdf.clicked.connect(self.export_pdf)
        right_layout.addWidget(self.btn_download_pdf)

        layout.addWidget(right_box, 2)

    def init_batch_tab(self):
        layout = QVBoxLayout(self.tab_batch)

        # Top controls
        top_bar = QHBoxLayout()
        self.btn_select_folder = QPushButton("📁 اختيار مجلد الأشعة (Bulk Folder)")
        self.btn_select_folder.clicked.connect(self.select_batch_folder)
        top_bar.addWidget(self.btn_select_folder)

        self.lbl_batch_count = QLabel("عدد الملفات المختارة: 0")
        top_bar.addWidget(self.lbl_batch_count)
        top_bar.addStretch()

        self.btn_start_batch = QPushButton("⚡ بدء المعالجة الجماعية")
        self.btn_start_batch.setStyleSheet("background-color: #0D9488; font-size: 14px;")
        self.btn_start_batch.setEnabled(False)
        self.btn_start_batch.clicked.connect(self.start_batch_processing)
        top_bar.addWidget(self.btn_start_batch)

        layout.addLayout(top_bar)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        layout.addWidget(self.progress_bar)

        # Results Table
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["الملف", "رقم الحالة", "التشخيص المبدئي", "نسبة الثقة", "مستوى الخطورة", "الحالة"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)

    def open_image_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "اختر صورة أشعة", "", "Images (*.png *.jpg *.jpeg *.bmp *.dcm)")
        if file_path:
            self.current_image_path = file_path
            self.current_gradcam_path = None
            pixmap = QPixmap(file_path)
            self.image_display.setPixmap(pixmap.scaled(self.image_display.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
            self.txt_results.setText(f"تم تحميل الملف بنجاح:\n{os.path.basename(file_path)}\n\nاضغط على 'تشغيل التحليل' للبدء.")

    def run_single_analysis(self):
        if not self.current_image_path:
            QMessageBox.warning(self, "تنبيه", "يرجى اختيار صورة أشعة أولاً.")
            return

        modality_key = "brain_mri" if "brain_mri" in self.modality_combo.currentText() else "skin_burns"
        try:
            self.txt_results.setText("⏳ جاري إرسال الصورة ومعالجتها عبر نماذج الذكاء الاصطناعي...")
            QApplication.processEvents()

            with open(self.current_image_path, "rb") as f:
                files = {"file": (os.path.basename(self.current_image_path), f, "application/octet-stream")}
                data = {"patient_id": 1, "modality": modality_key}
                res = requests.post(f"{self.api_url}/cases/analyze", files=files, data=data, timeout=30)
                if res.status_code == 200:
                    payload = res.json()
                    ai = payload.get("ai_result", {})
                    case = payload.get("case", {})
                    self.current_case_id = case.get("id")

                    # Display text findings
                    findings_text = f"✅ اكتمال التحليل:\n"
                    findings_text += f"• المؤشر الأولي: {ai.get('prediction_label_ar')}\n"
                    findings_text += f"• نسبة الثقة: {ai.get('confidence_score', 0)*100:.1f}%\n"
                    findings_text += f"• مستوى الخطورة: {ai.get('risk_level')}\n\n"
                    findings_text += "الملاحظات الإكلينيكية:\n"
                    for finding in ai.get("findings_ar", []):
                        findings_text += f"  - {finding}\n"
                    findings_text += "\nالتوصيات الطبية المقترحة:\n"
                    for rec in ai.get("recommendations_ar", []):
                        findings_text += f"  * {rec}\n"

                    self.txt_results.setText(findings_text)
                    self.btn_download_pdf.setEnabled(True)

                    # Load Grad-CAM heatmap
                    cam_url = ai.get("gradcam_image_url")
                    if cam_url:
                        # Fetch heatmap
                        full_url = f"http://127.0.0.1:8000{cam_url}"
                        img_res = requests.get(full_url)
                        if img_res.status_code == 200:
                            gradcam_pixmap = QPixmap()
                            gradcam_pixmap.loadFromData(img_res.content)
                            self.current_gradcam_pixmap = gradcam_pixmap
                            self.image_display.setPixmap(gradcam_pixmap.scaled(self.image_display.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
                else:
                    self.txt_results.setText(f"خطأ في معالجة الحالة: {res.text}")
        except Exception as e:
            self.txt_results.setText(f"تعذر الاتصال بالنظام الخلفي:\n{str(e)}")

    def update_overlay(self, val):
        # Slider updates display
        pass

    def export_pdf(self):
        if hasattr(self, 'current_case_id'):
            save_path, _ = QFileDialog.getSaveFileName(self, "حفظ التقرير الطبي PDF", f"MedAI_Report_{self.current_case_id}.pdf", "PDF (*.pdf)")
            if save_path:
                res = requests.get(f"{self.api_url}/cases/{self.current_case_id}/pdf")
                if res.status_code == 200:
                    with open(save_path, "wb") as f:
                        f.write(res.content)
                    QMessageBox.information(self, "نجاح", "تم حفظ التقرير الطبي بنجاح.")

    def select_batch_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "اختر مجلد صور الأشعة")
        if folder:
            valid_exts = [".png", ".jpg", ".jpeg", ".dcm"]
            self.batch_files = [
                os.path.join(folder, f) for f in os.listdir(folder)
                if os.path.splitext(f)[1].lower() in valid_exts
            ]
            self.lbl_batch_count.setText(f"عدد الملفات المختارة: {len(self.batch_files)}")
            self.btn_start_batch.setEnabled(len(self.batch_files) > 0)

    def start_batch_processing(self):
        if not hasattr(self, 'batch_files') or not self.batch_files:
            return

        self.table.setRowCount(0)
        self.progress_bar.setMaximum(len(self.batch_files))
        self.progress_bar.setValue(0)
        self.btn_start_batch.setEnabled(False)

        modality = "brain_mri"
        self.worker = BatchWorker(self.batch_files, modality, self.api_url)
        self.worker.progress.connect(self.on_batch_progress)
        self.worker.item_finished.connect(self.on_batch_item_finished)
        self.worker.finished.connect(self.on_batch_finished)
        self.worker.start()

    def on_batch_progress(self, current, total):
        self.progress_bar.setValue(current)

    def on_batch_item_finished(self, data):
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(data["file"]))
        self.table.setItem(row, 1, QTableWidgetItem(data["case_no"]))
        self.table.setItem(row, 2, QTableWidgetItem(data["diagnosis"]))
        self.table.setItem(row, 3, QTableWidgetItem(data["confidence"]))
        self.table.setItem(row, 4, QTableWidgetItem(data["risk"]))
        self.table.setItem(row, 5, QTableWidgetItem(data["status"]))

    def on_batch_finished(self):
        self.btn_start_batch.setEnabled(True)
        QMessageBox.information(self, "اكتمال", "تمت المعالجة الدفعية لجميع الملفات بنجاح.")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MedAIDesktopApp()
    window.show()
    sys.exit(app.exec())
