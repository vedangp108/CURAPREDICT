from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from . import views

urlpatterns = [
    # Core Medical APIs
    path('predict/', views.predict_breast_cancer, name='predict_breast_cancer'),
    path('predict-image/', views.predict_image, name='predict_image'),
    path('export-report/', views.generate_pdf_report, name='export_report'),
    
    # Advanced 10/10 Enterprise Features
    path('history/', views.prediction_history, name='prediction_history'),
    path('chat/', views.ai_chat_assistant, name='ai_chat_assistant'),
    
    # Security / Auth APIs
    path('token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('register/', views.register_user, name='register_user'),
    path('me/', views.current_user, name='current_user'),
]
