# CuraPredict Enterprise Architecture & ML System Design

## PART 1 — FEATURE SYSTEM DESIGN

### Core (Must-Have)
1. **Pre-trained CNN Imaging Pipeline**
   - **Problem:** Mock models don’t prove deep learning competency.
   - **Why it matters:** Shows you understand transfer learning in computer vision.
   - **Backend:** Load `torchvision.models.resnet18(pretrained=True)`, modify `fc` layer to 1 output, pass DICOM array as Tensor.
   - **Frontend:** Dropzone UI for `.dcm` and `.png`.
   - **Complexity:** Medium
2. **Synthetic Big-Data Generator**
   - **Problem:** 569 rows is too small for enterprise ML training.
   - **Why it matters:** Proves you know how to handle synthetic augmentation and data scaling.
   - **Backend:** Gaussian noise augmentation script generating 20,000+ rows.
   - **Complexity:** Low

### Advanced (Differentiators)
3. **SHAP Explainability Engine**
   - **Problem:** ML models are black boxes. Doctors need to know *why*.
   - **Why it matters:** Explainable AI (XAI) is the #1 requirement in medical ML.
   - **Backend:** `shap.TreeExplainer(model)` returning SHAP values per feature.
   - **Frontend:** Force-directed graph or simple progress bars showing positive/negative contribution.
   - **Complexity:** High
4. **PDF Clinical Report Generation**
   - **Problem:** Doctors need printable records for EHR systems.
   - **Why it matters:** Bridges the gap between web app and real-world clinical workflow.
   - **Backend:** `ReportLab` or `WeasyPrint` generating a PDF from prediction JSON.
   - **Complexity:** Medium
5. **JWT Authentication & Rate Limiting**
   - **Problem:** Medical data must be secure and APIs protected from abuse.
   - **Why it matters:** Mandatory for production and HIPAA compliance.
   - **Backend:** `djangorestframework-simplejwt` and `django-ratelimit`.
   - **Complexity:** Medium

### Expert (Research-Level)
6. **Data Drift Detection (Simulated)**
   - **Problem:** In production, data distribution changes over time, breaking models.
   - **Why it matters:** Demonstrates senior-level MLOps knowledge.
   - **Backend:** Calculate Kolmogorov-Smirnov (KS) test between training distribution and live incoming requests. Log drift warnings.
   - **Complexity:** High
7. **LLM Diagnostics Assistant**
   - **Problem:** Complex SHAP values are hard to read.
   - **Why it matters:** Shows AI convergence (Classical ML + GenAI).
   - **Backend:** Send raw RF stats to LangChain/OpenAI prompt: *"Explain this tumor metric to a patient."*
   - **Complexity:** High

---

## PART 2 — ARCHITECTURE EVOLUTION

```text
[ React Frontend (Vite) ]
   │
   ├─> /predict (Tabular JSON) ──────────┐
   ├─> /predict-image (DICOM Multipart) ─┤
   │                                     ▼
   │                          [ Django API Gateway ]
   │                                     │
[ JWT Auth ] ◄───────────────────────────┤
[ Rate Limiter ] ◄───────────────────────┤
                                         │
                   ┌─────────────────────┴─────────────────────┐
                   ▼                                           ▼
      [ Classical ML Engine ]                        [ Deep Learning Engine ]
      - Random Forest (.pkl)                         - ResNet-18 (.pth)
      - SHAP Explainer                               - PyTorch Transformers
      - Standard Scaler                              - PyDicom Parser
                   │                                           │
                   ▼                                           ▼
         [ PostgreSQL DB ] (Stores history, logs, auth)
                   │
         [ ReportLab Generator ] ──> PDF Response
```
**Data Flow:** Client sends JWT-authenticated request -> Django validates schema & limits rate -> Routes to Sklearn (Tabular) or PyTorch (Image) -> Calculates prediction & SHAP -> Logs to Postgres -> Returns to Client.

---

## PART 3 — ML ADVANCEMENTS

- **Cross-Validation:** Using `StratifiedKFold` ensures class balance across 5 folds during training, proving the model isn't overfitting to a lucky split.
- **Threshold Tuning:** Instead of a strict `0.5` probability cutoff, medical systems heavily penalize False Negatives (missing a cancer). We tune the threshold to `0.3` to maximize **Recall**.
- **Confidence Calibration:** `CalibratedClassifierCV` ensures the probability output (e.g., 85%) actually translates to an 85% real-world likelihood.

---

## PART 4 — EXPLAINABILITY SYSTEM (SHAP)

**Backend Implementation (views.py):**
```python
import shap
# Assuming rf_model is loaded
explainer = shap.TreeExplainer(rf_model)
shap_values = explainer.shap_values(X_scaled) 

# Extract values for the single prediction
contributions = dict(zip(FEATURE_NAMES, shap_values[1][0])) # Class 1 (Malignant) contributions
```
**API Response Format:**
```json
{
  "prediction": "Malignant",
  "probability": 0.89,
  "shap_values": {
    "radius_mean": 0.12,
    "texture_mean": 0.05,
    "perimeter_mean": -0.01 
  }
}
```

---

## PART 5 — ANALYTICS & MONITORING

- **Metrics to Track:** Input feature distributions (mean, variance), Prediction confidence average, Request latency.
- **Drift Simulation:** Run a nightly Celery task comparing rolling 7-day input averages against the baseline `breast_cancer.csv`. Store logs in rolling `.json` lines or Postgres `MonitoringLog` table.

---

## PART 6 — PRODUCTION FEATURES

**JWT Implementation:**
1. `pip install djangorestframework-simplejwt`
2. Add to `REST_FRAMEWORK` default authentication classes in `settings.py`.
3. Create `/api/token/` and `/api/token/refresh/` endpoints.
4. React stores the Token in `localStorage` and appends `Authorization: Bearer <token>` to Axios interactors.

---

## PART 7 — REPORT GENERATION

**Backend Code (ReportLab):**
```python
from reportlab.pdfgen import canvas
from django.http import HttpResponse

def generate_pdf(request):
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="clinical_report.pdf"'
    
    p = canvas.Canvas(response)
    p.setFont("Helvetica-Bold", 16)
    p.drawString(100, 800, "CuraPredict Clinical Report")
    p.setFont("Helvetica", 12)
    p.drawString(100, 780, f"Diagnosis: Malignant")
    p.drawString(100, 760, f"Confidence: 89%")
    p.drawString(100, 720, "Disclaimer: AI is for assistive purposes only.")
    p.showPage()
    p.save()
    return response
```

---

## PART 10 — INTERVIEW PREPARATION

**Feature 1: Dual-Pipeline Architecture (Sklearn + PyTorch)**
- *How to explain:* "I architected a micro-monolith that handles both tabular vector inputs via Random Forest and multi-dimensional matrices via PyTorch ResNet. I designed the API gateway to unify these distinct AI environments."
- *Follow-up:* Why didn't you use microservices?
- *Answer:* "For this scale, a single Django process handling both through separated memory namespaces maintains low latency without the infrastructure overhead of Kubernetes, though it's docker-ready for future splitting."

**Feature 2: SHAP & XAI (Explainable AI)**
- *How to explain:* "Black box models are unacceptable in healthcare. I integrated Game Theory (SHAP) to calculate exactly how much each feature shifted the base probability, creating trust with the clinicians."

**Feature 3: Synthetic Data Augmentation**
- *How to explain:* "To stress test my architecture, I augmented the 500-row sklearn dataset into 20,000 rows by applying Gaussian perturbation algorithms, testing my model's handling of variance and system load."

---

## PART 11 — DEPLOYMENT PLAN

1. **Backend (Render / Railway):** Dockerize the Django app using a Python 3.11 slim image. Set `gunicorn` as the WSGI server. Inject `.env` vars in the Render dashboard. Use Render's managed PostgreSQL.
2. **Frontend (Vercel):** Connect GitHub repo to Vercel. Set build command to `npm run build` and output to `dist`. Set VERCEL env variable `VITE_API_URL` to point to the Render backend URL.
3. **Connection:** Update Django `CORS_ALLOWED_ORIGINS` to accept the Vercel domain.
