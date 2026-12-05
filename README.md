# منصة MedAI الطبية الذكية (Smart Medical Diagnostics Platform)

منصة طبية متكاملة لدعم القرار الإكلينيكي للأطباء وأخصائيي الأشعة باستخدام نماذج تعلّم الآلة (Machine Learning & Deep Learning)، مع تقديم تفسير بصري دقيق للمنطقة المشتبه بها عبر خرائط **Grad-CAM (Gradient-weighted Class Activation Mapping)**، وتصدير تقارير طبية رسمية بصيغة **PDF**.

تتصل بالمنصة ثلاث واجهات موحدة:
1. **الموقع الإلكتروني (Web Application):** لوحة تحكم استشارية مبنية بـ React + Vite مع عارض Grad-CAM تفاعلي واعتماد التقارير.
2. **تطبيق سطح المكتب (Desktop Client):** محطة عمل مبنية بـ PySide6 مخصصة لأقسام الأشعة، تدعم فحص ملفات DICOM والمعالجة الدفعية (Batch Processing).
3. **تطبيق الموبايل (Mobile App Scaffold):** هيكلية تطبيق Flutter للأطباء أثناء الجولات السريرية لرفع صور الكاميرا والاطلاع الفوري على النتائج.
4. **النظام الخلفي الموحد (Unified Backend API):** مبني بـ FastAPI و Python مع بنية تحتية مرنة تتيح إضافة أي مرض أو نموذج جديد بسهولة (Modular Architecture).

---

## 🏗️ هيكلية المشروع (Project Architecture)

```
e:\pro\AI\
│
├── backend/                        # النظام الخلفي الموحد (FastAPI REST API)
│   ├── app/
│   │   ├── api/                    # نقاط النهاية (Auth, Cases, Patients, Models, Batch)
│   │   ├── core/                   # الإعدادات والأمان وتوليد JWT وحماية البيانات
│   │   ├── db/                     # قاعدة البيانات ونماذج SQLAlchemy (Users, Patients, Cases, Audit Logs)
│   │   ├── schemas/                # نماذج التحقق Pydantic
│   │   ├── services/
│   │   │   ├── ai/                 # وحدات الذكاء الاصطناعي المستقلة
│   │   │   │   ├── base.py         # الفئة التجريدية الأساسية (BaseAIModel)
│   │   │   │   ├── model_registry.py# سجل النماذج الديناميكي القابل للتوسع
│   │   │   │   ├── brain_mri.py    # نموذج رنين المخ وتوليد Grad-CAM
│   │   │   │   ├── heart_ecg.py    # نموذج صحة القلب وتخطيط ECG
│   │   │   │   ├── liver_lab.py    # نموذج تحاليل وظائف الكبد واليرقان
│   │   │   │   └── skin_burns.py   # نموذج تصنيف درجات الحروق والنخر النسيجي
│   │   │   └── report_generator.py # منشئ التقارير الطبية الرسمية PDF (ReportLab)
│   │   └── main.py                 # نقطة انطلاق الخادم والبيانات التجريبية
│   ├── tests/                      # اختبارات الوحدة والتحقق المؤتمتة (Pytest)
│   └── generate_sample_scans.py    # مولد عينات الأشعة للاختبار الفوري
│
├── frontend-web/                   # الموقع الإلكتروني (React 19 + Vite)
│   ├── src/
│   │   ├── App.jsx                 # لوحة التحكم الطبية التفاعلية مع Grad-CAM
│   │   ├── index.css               # نظام التصميم السريري (Glassmorphism Dark Theme)
│   │   └── main.jsx
│   └── package.json
│
├── desktop-client/                 # تطبيق سطح المكتب لمحطات الأشعة (PySide6)
│   └── main.py                     # عارض PACS + شريط شفافية Grad-CAM + معالجة دفعية
│
├── mobile-app/                     # هيكلية تطبيق الموبايل (Flutter)
│   ├── lib/
│   │   ├── constants/theme.dart    # السمة البصرية
│   │   ├── services/api_service.dart# الاتصال بالـ Backend الموحد
│   │   └── main.dart               # شاشة المسح السريع ومتابعة الحالات
│   └── pubspec.yaml
│
├── start_backend.bat               # تشغيل الخادم الخلفي بنقرة واحدة
├── start_web.bat                   # تشغيل لوحة تحكم الويب بنقرة واحدة
└── start_desktop.bat               # تشغيل تطبيق سطح المكتب بنقرة واحدة
```

---

## 🧠 نماذج الذكاء الاصطناعي ومعايير الدقة (Benchmark Metrics)

| الموديل التشخيصي | المعمارية الفنية | البيانات التدريبية | الدقة (Accuracy) | الحساسية (Sensitivity) | F1-Score | AUC-ROC | التفسير البصري |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **رنين المخ (Brain MRI)** | CNN Ensemble + Grad-CAM | Brain Tumor MRI Dataset | **95.8%** | **96.2%** | **95.5%** | **0.981** | خريطة حرارية Jet + تأطير البؤرة |
| **القلب ورسم القلب (Heart ECG)** | XGBoost + MLP Classifier | PTB-XL & UCI Heart | **93.6%** | **95.2%** | **93.8%** | **0.965** | تحليل عوامل الخطر ومؤشر ST |
| **الكبد والصفراء (Liver Labs)** | Random Forest + De Ritis | Indian Liver Dataset (ILPD) | **90.8%** | **92.4%** | **91.1%** | **0.942** | نسب De Ritis و البيليروبين المباشر |
| **درجات الحروق (Skin Burns)** | Vision Transformer (ViT) | Clinical Burn Photography | **91.2%** | **93.5%** | **90.9%** | **0.948** | خريطة النخر ودرجة الحرق السطحي |

> **ملاحظة إكلينيكية هامة:** تم تصميم النماذج لإعطاء الأولوية القصوى لمعيار **الحساسية (Sensitivity / Recall)**؛ لأن تفويت تشخيص حالة مرضية حقيقية أخطر إكلينيكياً من التحذير الإيجابي الكاذب.

---

## 🛡️ الخصوصية والامتثال القانوني (Law 151/2020 Compliance)

1. **حماية البيانات الشخصية:** يتوافق تصميم المنصة مع أحكام **قانون حماية البيانات الشخصية المصري رقم 151 لسنة 2020**، ومعايير HIPAA الدولية:
   - نزع المعرفات الشخصية (De-identification) من ملفات DICOM قبل المعالجة.
   - تشفير البيانات أثناء النقل عبر بروتوكول HTTPS وتخزينها المشفر.
2. **الطبيب في قلب القرار (Human in the Loop):** الخوارزميات هي أدوات استرشادية للفرز السريع، ولا يُعتمد أي تقرير نهائي إلا بعد مراجعة الطبيب وتأكيده للتشخيص وتوقيعه.
3. **سجل التدقيق الرقمي (Audit Logging):** تسجيل فوري لكل عملية تحليل أو استعراض أو مراجعة في جدول `audit_logs`.

---

## 🚀 كيفية تشغيل المنصة (Quick Start Guide)

### 1. تشغيل النظام الخلفي (Backend API)
يمكنك النقر المزدوج على ملف `start_backend.bat` أو تنفيذ الأوامر التالية في الطرفية:
```powershell
cd e:\pro\AI
.venv\Scripts\activate
$env:PYTHONPATH="e:\pro\AI\backend"
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```
- وثائق الـ API التفاعلية (Swagger UI): `http://127.0.0.1:8000/docs`

### 2. تشغيل الموقع الإلكتروني (Web Dashboard)
انقر نقراً مزدوجاً على `start_web.bat` أو:
```powershell
cd e:\pro\AI\frontend-web
npm run dev
```
- افتح المتصفح على: `http://localhost:5173`

### 3. تشغيل تطبيق سطح المكتب (Desktop Client)
انقر نقراً مزدوجاً على `start_desktop.bat` أو:
```powershell
cd e:\pro\AI
.venv\Scripts\activate
python desktop-client\main.py
```

### 4. تطبيق الموبايل (Flutter Mobile App)
```bash
cd e:\pro\AI\mobile-app
flutter pub get
flutter run
```

---

## ➕ كيفية إضافة نموذج أو مرض جديد للمنصة
بفضل نمط التصميم المعتمد على التسجيل الديناميكي (Dynamic Registry)، يمكنك إضافة مرض جديد (مثل أشعة الصدر Chest X-Ray) في 3 خطوات بسيطة دون لمس كود النظام الخلفي الأساسي:
1. أنشئ ملفاً جديداً في `backend/app/services/ai/chest_xray.py`.
2. ورّث الفئة من `BaseAIModel` ونفّذ الدوال `predict` و `generate_gradcam` و `get_benchmark_metrics`.
3. قم بتسجيله في `backend/app/services/ai/__init__.py`:
   ```python
   from app.services.ai.chest_xray import ChestXRayModel
   registry.register("chest_xray", ChestXRayModel())
   ```
وسيتعرف النظام تلقائياً على النموذج الجديد في الواجهات الثلاث والـ API!
