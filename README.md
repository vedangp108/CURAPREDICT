# CuraPredict - Medical AI Assistant

CuraPredict is an advanced medical prediction system that leverages machine learning to assist in evaluating breast cancer risk factors based on medical data.

**Note:** This tool is for educational and screening assistance purposes only. It should not be used as a substitute for professional medical advice, diagnosis, or treatment.

## Architecture
- **Frontend:** React.js, TailwindCSS, Vite, Axios
- **Backend:** Django, Django REST Framework
- **Machine Learning:** Scikit-Learn (RandomForestClassifier), Joblib

## Prerequisites
- Node.js (v18+)
- Python (3.10+)

## Installation & Setup

### 1. Backend Setup
Open a terminal and navigate to the project root:
```bash
# Optional: Create and activate a virtual environment
python -m venv venv
# Windows: venv\Scripts\activate
# Unix: source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create the ML model (Train it on the internal Scikit-Learn dataset)
cd ml_pipeline
python train_model.py
cd ..

# Run the Django server
python manage.py runserver
```
The backend API will run on `http://localhost:8000/api/predict/`.

### 2. Frontend Setup
Open a second terminal and navigate to the project root:
```bash
# Install frontend dependencies
npm install

# Start the Vite development server
npm run dev
```
The frontend will be available at `http://localhost:5173`. 

## Sample API Request
```bash
curl -X POST http://localhost:8000/api/predict/ \
-H "Content-Type: application/json" \
-d '{
  "radius": 17.99,
  "texture": 10.38,
  "perimeter": 122.8,
  "area": 1001.0,
  "smoothness": 0.1184
}'
```

**Sample API Response:**
```json
{
  "prediction": "Malignant",
  "probability": 0.94,
  "confidence": "High",
  "important_features": [
    {"name": "mean area", "relative_impact": 0.089},
    {"name": "mean perimeter", "relative_impact": 0.076},
    {"name": "mean radius", "relative_impact": 0.045}
  ]
}
```