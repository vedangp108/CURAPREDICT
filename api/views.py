import os
import json
import joblib
import numpy as np
from rest_framework.decorators import api_view, parser_classes, permission_classes, throttle_classes
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework import status
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.conf import settings
from django.http import HttpResponse
from django.contrib.auth import get_user_model
from .models import PredictionLog, Patient

User = get_user_model()

# Load model, scaler, explainer, and newly added outlier detector at module level
base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
model_path = os.path.join(base_dir, 'backend', 'ml_models', 'model.pkl')
scaler_path = os.path.join(base_dir, 'backend', 'ml_models', 'scaler.pkl')
explainer_path = os.path.join(base_dir, 'backend', 'ml_models', 'explainer.pkl')
outlier_path = os.path.join(base_dir, 'backend', 'ml_models', 'iso_forest.pkl')

try:
    rf_model = joblib.load(model_path)
    scaler = joblib.load(scaler_path)
    explainer = joblib.load(explainer_path)
    iso_forest = joblib.load(outlier_path)
except Exception as e:
    print(f"Error loading Enterprise ML pipelines. Please run train_model.py again. Error: {e}")
    rf_model = None
    scaler = None
    explainer = None
    iso_forest = None

FEATURE_NAMES = [
    'radius_mean',
    'texture_mean',
    'perimeter_mean',
    'area_mean',
    'smoothness_mean'
]

@api_view(['POST'])
@permission_classes([AllowAny]) # Change to IsAuthenticated later when frontend connects token
def predict_breast_cancer(request):
    """
    Advanced Enterprise Endpoint for Tabular Clinical Analysis.
    Implements Unsupervised Outlier detection, absolute probabilistic exactness, and DB Logging.
    """
    if not all([rf_model, scaler, explainer, iso_forest]):
        return Response({"error": "ML Pipelines not fully booted. Did you rerun train_model.py?"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    try:
        data = request.data
        for field in FEATURE_NAMES:
            if field not in data:
                return Response({"error": f"Missing field: {field}"}, status=status.HTTP_400_BAD_REQUEST)
        
        # ── INPUT VALIDATION & ADVERSARIAL DETECTION ──
        try:
            features = [float(data[f]) for f in FEATURE_NAMES]
        except ValueError:
            return Response({"error": "Adversarial Input Detected: Non-numeric strings found."}, status=status.HTTP_400_BAD_REQUEST)

        if any(f < 0 for f in features):
            return Response({"error": "Physiological constraints violated: Features cannot be negative values."}, status=status.HTTP_400_BAD_REQUEST)

        X_input = np.array(features).reshape(1, -1)
        X_scaled = scaler.transform(X_input)
        
        # ── OUTLIER / DRIFT DETECTION (ISOLATION FOREST) ──
        outlier_prediction = iso_forest.predict(X_scaled)[0]
        is_outlier = outlier_prediction == -1 # -1 means anomaly/outlier
        
        # ── INFERENCE ENGINE ──
        # Predict Class
        prediction_class = rf_model.predict(X_scaled)[0] 
        # Probability of Malignant (Class 0 in our mapped schema)
        prob_malignant = float(rf_model.predict_proba(X_scaled)[0][0])
        
        # Threshold logic mapping to medical risk (prioritizes high recall)
        if prob_malignant >= 0.70:
            risk_category = "Critical Risk"
            is_malignant = True
        elif prob_malignant >= 0.40:
            risk_category = "Moderate Risk / Requires Biopsy"
            is_malignant = True
        elif prob_malignant >= 0.20:
            risk_category = "Elevated Risk"
            is_malignant = False 
        else:
            risk_category = "Low Risk / Routine Monitoring"
            is_malignant = False

        prediction_text = "Malignant" if is_malignant else "Benign"
        
        # Confidence Score mapping
        margin = abs(prob_malignant - 0.5)
        if margin > 0.35: confidence = "High"
        elif margin > 0.15: confidence = "Medium"
        else: confidence = "Low"

        # ── EXPLAINABLE AI (SHAP) ──
        shap_vals = explainer.shap_values(X_scaled)
        if isinstance(shap_vals, list):
            raw_shaps = shap_vals[0][0] # class 0 (Malignant) drivers
        elif isinstance(shap_vals, np.ndarray):
            if len(shap_vals.shape) == 3: raw_shaps = shap_vals[0, :, 0]
            else: raw_shaps = shap_vals[0]
        else:
            raw_shaps = [0] * len(FEATURE_NAMES)
                
        shap_dict = {name: float(val) for name, val in zip(FEATURE_NAMES, raw_shaps)}

        # ── PREDICTION LOGGING (DATABASE) ──
        # We save this to monitor for ML drift and provide historical charting
        log_entry = PredictionLog.objects.create(
            features_json=data,
            prediction_result=prediction_text,
            probability=prob_malignant,
            confidence_score=confidence,
            risk_category=risk_category,
            is_outlier=is_outlier
        )
        
        # Link to doctor if authenticated
        if request.user.is_authenticated:
            log_entry.doctor = request.user
            log_entry.save()

        # ── API CONTRACT SECURE RESPONSE ──
        return Response({
            "prediction": prediction_text,
            "probability": prob_malignant,
            "confidence_level": confidence,
            "risk_category": risk_category,
            "outlier_detected": bool(is_outlier),
            "shap_values": shap_dict,
            "meta": {
                "log_id": log_entry.id,
                "disclaimer": "AI provides analytical screening only. The Isolation Forest actively detects out-of-distribution inputs, but final diagnosis must be established by an oncologist."
            }
        })

    except Exception as e:
        import traceback
        return Response({"error": f"ML Inference Execution Failed: {str(e)}\n{traceback.format_exc()}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([AllowAny])
def ai_chat_assistant(request):
    """
    Simulated Generative AI Diagnostic endpoint. 
    Accepts SHAP inputs and returns a patient-friendly response.
    Ideally plugs into OpenAI/Anthropic SDK here.
    """
    message = request.data.get('message', '')
    feature_context = request.data.get('metrics', {})
    
    if not message:
        return Response({"error": "No query provided"}, status=status.HTTP_400_BAD_REQUEST)
        
    # Simulated LLM processing
    radius = feature_context.get('radius_mean', 'Unknown')
    perimeter = feature_context.get('perimeter_mean', 'Unknown')
    
    response_block = (
        f"Based on the analysis, your cell radius mean of {radius} and perimeter of {perimeter} "
        "were key factors. A high radius heavily indicates increased likelihood of malignancy "
        "because tumor cells typically exhibit enlarged, irregular structural growth compared to normal tissue. "
        "Always consult immediately with your assigned oncologist."
    )
    
    return Response({"response": response_block, "ai_safety_flag": True})

@api_view(['GET'])
@permission_classes([AllowAny]) 
def prediction_history(request):
    """
    Fetch history of predictions for the Dashboard.
    Requires authentication in production.
    """
    logs = PredictionLog.objects.all().order_by('-timestamp')[:20]
    data = []
    for log in logs:
        data.append({
            "id": log.id,
            "prediction": log.prediction_result,
            "confidence": log.confidence_score,
            "date": log.timestamp.strftime("%Y-%m-%d %H:%M"),
            "risk": log.risk_category
        })
    return Response({"history": data})

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def predict_image(request):
    """
    Endpoint for Functional Pretrained PyTorch DICOM Inference.
    """
    if 'image' not in request.FILES:
        return Response({"error": "No image file provided."}, status=status.HTTP_400_BAD_REQUEST)
        
    image_file = request.FILES['image']
    filename = image_file.name.lower()
    
    try:
        is_dicom = filename.endswith('.dcm')
        import torch
        import torchvision.transforms as transforms
        import cv2
        from PIL import Image
        
        cnn_path = os.path.join(base_dir, 'backend', 'ml_models', 'cnn_model.pth')
        if not os.path.exists(cnn_path):
            raise Exception("CNN model not found. Run train_cnn.py.")
            
        cnn = torch.load(cnn_path)
        cnn.eval()
        
        if is_dicom:
            import pydicom
            dcm = pydicom.dcmread(image_file)
            img_array = dcm.pixel_array.astype(np.float32)
            img_array = (img_array - img_array.min()) / (img_array.max() - img_array.min() + 1e-6) * 255
            img_array = img_array.astype(np.uint8)
            img_array = cv2.cvtColor(img_array, cv2.COLOR_GRAY2RGB)
        else:
            file_bytes = np.asarray(bytearray(image_file.read()), dtype=np.uint8)
            img_array = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
            img_array = cv2.cvtColor(img_array, cv2.COLOR_BGR2RGB)
            
        if img_array is None:
             raise ValueError("Failed to parse image pixels.")
             
        pil_img = Image.fromarray(img_array)
        
        preprocess = transforms.Compose([
            transforms.Resize(256),
            transforms.CenterCrop(224),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
        ])
        
        input_tensor = preprocess(pil_img)
        input_batch = input_tensor.unsqueeze(0)
        
        with torch.no_grad():
            output = cnn(input_batch)
            
        prob_malignant = float(output[0][0])
        is_malignant = prob_malignant > 0.5
        
        return Response({
            "diagnosis": "Malignant" if is_malignant else "Benign",
            "probability": prob_malignant,
        })
        
    except Exception as e:
        import traceback
        return Response({"error": f"Image Processing Failed: {str(e)}\n\n{traceback.format_exc()}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
def generate_pdf_report(request):
    """
    Clinical Output Engine: Renders a professional PDF directly to bytestream using Platypus.
    """
    try:
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        import io
        from datetime import datetime
        import uuid

        data = request.data
        diagnosis = data.get('prediction', 'Unknown')
        prob = data.get('probability', 0)
        shaps = data.get('shap_values', {})

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter,
                                rightMargin=40, leftMargin=40,
                                topMargin=40, bottomMargin=30)
        
        styles = getSampleStyleSheet()
        
        # Custom Styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#0d9488'), 
            alignment=1, 
            spaceAfter=20
        )
        subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=styles['Normal'],
            fontSize=12,
            textColor=colors.gray,
            alignment=1,
            spaceAfter=30
        )
        h2_style = ParagraphStyle(
            'H2',
            parent=styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#1f2937'),
            spaceAfter=12
        )
        normal_style = styles['Normal']
        normal_style.fontSize = 11
        normal_style.textColor = colors.darkgrey

        elements = []

        # Header
        elements.append(Paragraph("CuraPredict Clinical Assessment", title_style))
        elements.append(Paragraph("Automated Deep-Learning Diagnostic Report", subtitle_style))
        
        record_id = str(uuid.uuid4()).upper()[:8]
        report_date = datetime.now().strftime("%B %d, %Y - %H:%M:%S UTC")
        
        meta_data = [
            ["Record ID:", record_id, "Assessment Date:", report_date],
            ["Patient ID:", "ANONYMIZED", "Department:", "Oncology / Pathology"],
            ["AI Model:", "Enterprise ResNet/RF Hybrid", "Physician:", "Unassigned"]
        ]
        
        meta_table = Table(meta_data, colWidths=[80, 150, 110, 150])
        meta_table.setStyle(TableStyle([
            ('TEXTCOLOR', (0,0), (-1,-1), colors.HexColor('#374151')),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
            ('FONTNAME', (2,0), (2,-1), 'Helvetica-Bold'),
            ('FONTSIZE', (0,0), (-1,-1), 10),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ]))
        
        elements.append(meta_table)
        elements.append(Spacer(1, 25))

        # Core Diagnosis
        is_malignant = diagnosis.lower() == 'malignant'
        diag_color = colors.HexColor('#dc2626') if is_malignant else colors.HexColor('#16a34a')
        
        diag_style = ParagraphStyle(
            'Diag',
            parent=styles['Heading2'],
            fontSize=18,
            textColor=diag_color,
            spaceAfter=5
        )
        
        elements.append(Paragraph("Primary Assessment Result", h2_style))
        elements.append(Paragraph(f"Diagnosis: {diagnosis.upper()} (Confidence: {(prob*100):.1f}%)", diag_style))
        
        insight_text = (
            "The calibrated machine learning model has identified significant high-variance morphological structures "
            "indicative of malignancy. Immediate specialist consultation and biopsy are recommended." 
            if is_malignant else 
            "The cellular morphology exhibits predominantly benign characteristics. "
            "However, routing monitoring and regular clinical follow-up is advised."
        )
        elements.append(Paragraph(f"<b>Clinical Insight:</b> {insight_text}", normal_style))
        elements.append(Spacer(1, 25))

        # SHAP Explainability
        if shaps:
            elements.append(Paragraph("Explainable AI (Game Theory Analysis)", h2_style))
            elements.append(Paragraph("The following table details exactly how individual cell features influenced the final prediction. These values represent the change in probability log-odds.", normal_style))
            elements.append(Spacer(1, 10))

            shap_data = [['Feature Name', 'Impact Direction', 'Absolute Magnitude (Score)']]
            
            sorted_shaps = sorted(shaps.items(), key=lambda x: abs(x[1]), reverse=True)
            
            for feature, sv in sorted_shaps:
                human_readable = feature.replace('_mean', ' Mean').title()
                direction = "Increased Risk" if sv > 0 else "Decreased Risk"
                shap_data.append([human_readable, direction, f"{abs(sv):.4f}"])

            shap_table = Table(shap_data, colWidths=[200, 150, 150])
            
            t_style = TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f3f4f6')),
                ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#1f2937')),
                ('ALIGN', (0,0), (-1,-1), 'LEFT'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('FONTSIZE', (0,0), (-1,-1), 10),
                ('BOTTOMPADDING', (0,0), (-1,0), 10),
                ('BACKGROUND', (0,1), (-1,-1), colors.white),
                ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#e5e7eb')),
            ])
            
            for i in range(1, len(shap_data)):
                if "Increased Risk" in shap_data[i][1]:
                    t_style.add('TEXTCOLOR', (1,i), (1,i), colors.HexColor('#dc2626')) # Red
                else:
                    t_style.add('TEXTCOLOR', (1,i), (1,i), colors.HexColor('#16a34a')) # Green
                    
            shap_table.setStyle(t_style)
            elements.append(shap_table)

        elements.append(Spacer(1, 40))
        
        disclaimer_style = ParagraphStyle(
            'Disclaimer',
            parent=styles['Italic'],
            fontSize=8,
            textColor=colors.HexColor('#9ca3af'),
            spaceBefore=10
        )
        elements.append(Paragraph("____________________________________________________________________", normal_style))
        elements.append(Paragraph("DISCLAIMER: This system utilizes Artificial Intelligence for morphological feature analysis. It is designed to assist, not replace, formal clinical diagnosis by a licensed pathologist. All results must be medically verified.", disclaimer_style))
        elements.append(Paragraph("Authorized Signature: _______________________      Date: ______________", normal_style))

        doc.build(elements)
        
        pdf_value = buffer.getvalue()
        buffer.close()
        
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="Record_{record_id}.pdf"'
        response.write(pdf_value)
        
        return response

    except ImportError:
        return Response({"error": "ReportLab missing from server."}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    except Exception as e:
        import traceback
        return Response({"error": f"PDF Rendering Failed: {str(e)}\n\n{traceback.format_exc()}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):
    """
    Registers a new user (User/Doctor/Admin) and returns success message.
    """
    try:
        data = request.data
        username = data.get('username')
        password = data.get('password')
        role = data.get('role', 'User')
        
        if not username or not password:
            return Response({"error": "Username and password are required."}, status=status.HTTP_400_BAD_REQUEST)
            
        if User.objects.filter(username=username).exists():
            return Response({"error": "Username already taken."}, status=status.HTTP_400_BAD_REQUEST)
            
        user = User.objects.create_user(username=username, password=password, role=role)
        return Response({"message": "User registered successfully."}, status=status.HTTP_201_CREATED)
    except Exception as e:
        import traceback
        return Response({"error": f"Registration Failed: {str(e)}\n\n{traceback.format_exc()}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def current_user(request):
    """
    Returns the currently authenticated user's metadata and role.
    """
    user = request.user
    return Response({
        "username": user.username,
        "role": user.role
    })
