"""
Serializers for CuraPredict API - Advanced medical prediction system.
Handles serialization/deserialization of models with validation.
"""

from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from django.contrib.auth import get_user_model
from .models import (
    Patient, PredictionLog, PredictionReport, AuditLog, Notification,
    MLModel, BatchPredictionJob
)
from .exceptions import FeatureInputValidator

User = get_user_model()


# ═════════════════════════════════════════════════════════════════
# USER SERIALIZERS
# ═════════════════════════════════════════════════════════════════

class UserSerializer(serializers.ModelSerializer):
    """Serializer for user registration and profile."""
    
    email = serializers.EmailField(
        validators=[UniqueValidator(queryset=User.objects.all())]
    )
    password = serializers.CharField(write_only=True, min_length=12)
    password_confirm = serializers.CharField(write_only=True, min_length=12)
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'password', 'password_confirm', 'role', 'phone_number',
            'profile_picture', 'is_verified'
        ]
        read_only_fields = ['id', 'is_verified']
    
    def validate(self, attrs):
        if attrs['password'] != attrs.pop('password_confirm'):
            raise serializers.ValidationError("Passwords do not match.")
        return attrs
    
    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    """Detailed user profile with extended fields."""
    
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'role', 'phone_number', 'profile_picture', 'license_number',
            'specialization', 'is_verified', 'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'is_verified']


# ═════════════════════════════════════════════════════════════════
# PATIENT SERIALIZERS
# ═════════════════════════════════════════════════════════════════

class PatientSerializer(serializers.ModelSerializer):
    """Serializer for patient information with HIPAA compliance."""
    
    age = serializers.ReadOnlyField(source='get_age')
    assigned_doctor_name = serializers.CharField(
        source='assigned_doctor.get_full_name', read_only=True
    )
    
    class Meta:
        model = Patient
        fields = [
            'id', 'patient_id', 'assigned_doctor', 'assigned_doctor_name',
            'date_of_birth', 'age', 'gender', 'medical_history',
            'medication_list', 'allergies', 'emergency_contact',
            'emergency_contact_phone', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'patient_id', 'created_at', 'updated_at']


# ═════════════════════════════════════════════════════════════════
# PREDICTION SERIALIZERS
# ═════════════════════════════════════════════════════════════════

class TabularPredictionInputSerializer(serializers.Serializer):
    """Validates and serializes tabular prediction input."""
    
    radius_mean = serializers.FloatField(min_value=0)
    texture_mean = serializers.FloatField(min_value=0)
    perimeter_mean = serializers.FloatField(min_value=0)
    area_mean = serializers.FloatField(min_value=0)
    smoothness_mean = serializers.FloatField(min_value=0)
    
    def validate(self, attrs):
        is_valid, errors = FeatureInputValidator.validate(attrs)
        if not is_valid:
            raise serializers.ValidationError(errors)
        return attrs


class PredictionLogDetailSerializer(serializers.ModelSerializer):
    """Detailed prediction log with all information."""
    
    doctor_name = serializers.CharField(source='doctor.get_full_name', read_only=True)
    patient_id = serializers.CharField(source='patient.patient_id', read_only=True)
    
    class Meta:
        model = PredictionLog
        fields = [
            'id', 'patient', 'patient_id', 'doctor', 'doctor_name',
            'prediction_result', 'probability', 'confidence_score',
            'risk_category', 'model_version', 'algorithm_type',
            'is_outlier', 'outlier_score', 'feature_importance',
            'is_reviewed', 'review_notes', 'prediction_type',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'prediction_result', 'probability', 'confidence_score',
            'created_at', 'updated_at'
        ]


class PredictionLogListSerializer(serializers.ModelSerializer):
    """Lightweight prediction log for listing."""
    
    doctor_name = serializers.CharField(source='doctor.get_full_name', read_only=True)
    
    class Meta:
        model = PredictionLog
        fields = [
            'id', 'patient', 'doctor', 'doctor_name', 'prediction_result',
            'probability', 'confidence_score', 'risk_category',
            'is_outlier', 'created_at'
        ]
        read_only_fields = '__all__'


# ═════════════════════════════════════════════════════════════════
# REPORT SERIALIZERS
# ═════════════════════════════════════════════════════════════════

class PredictionReportSerializer(serializers.ModelSerializer):
    """Serializer for prediction reports."""
    
    prediction = PredictionLogDetailSerializer(source='prediction_log', read_only=True)
    generated_by_name = serializers.CharField(
        source='generated_by.get_full_name', read_only=True
    )
    
    class Meta:
        model = PredictionReport
        fields = [
            'id', 'prediction_log', 'prediction', 'title', 'description',
            'clinical_summary', 'recommendations', 'generated_by',
            'generated_by_name', 'pdf_file', 'csv_file', 'generated_at',
            'shared_with_patient', 'shared_at'
        ]
        read_only_fields = [
            'id', 'generated_at', 'pdf_file', 'csv_file'
        ]


# ═════════════════════════════════════════════════════════════════
# AUDIT & NOTIFICATION SERIALIZERS
# ═════════════════════════════════════════════════════════════════

class AuditLogSerializer(serializers.ModelSerializer):
    """Serializer for audit logs."""
    
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    
    class Meta:
        model = AuditLog
        fields = [
            'id', 'user', 'user_name', 'action', 'entity_type', 'entity_id',
            'old_values', 'new_values', 'ip_address', 'request_method',
            'request_path', 'created_at'
        ]
        read_only_fields = '__all__'


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for notifications."""
    
    class Meta:
        model = Notification
        fields = [
            'id', 'user', 'title', 'message', 'notification_type',
            'related_model', 'related_id', 'is_read', 'created_at', 'read_at'
        ]
        read_only_fields = [
            'id', 'user', 'created_at', 'read_at'
        ]


# ═════════════════════════════════════════════════════════════════
# ML MODEL SERIALIZERS
# ═════════════════════════════════════════════════════════════════

class MLModelSerializer(serializers.ModelSerializer):
    """Serializer for ML model versions."""
    
    class Meta:
        model = MLModel
        fields = [
            'id', 'version', 'model_type', 'description', 'status',
            'accuracy', 'precision', 'recall', 'f1_score', 'auc_score',
            'training_date', 'training_data_size', 'training_duration_minutes',
            'deployed_at', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'created_at', 'updated_at'
        ]


# ═════════════════════════════════════════════════════════════════
# BATCH PREDICTION SERIALIZERS
# ═════════════════════════════════════════════════════════════════

class BatchPredictionJobSerializer(serializers.ModelSerializer):
    """Serializer for batch prediction jobs."""
    
    creator_name = serializers.CharField(
        source='creator.get_full_name', read_only=True
    )
    progress_percentage = serializers.SerializerMethodField()
    
    class Meta:
        model = BatchPredictionJob
        fields = [
            'id', 'creator', 'creator_name', 'title', 'description',
            'status', 'input_file', 'total_records', 'processed_records',
            'failed_records', 'progress_percentage', 'output_file',
            'error_log_file', 'execution_time_minutes', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'creator', 'status', 'processed_records', 'failed_records',
            'output_file', 'error_log_file', 'created_at', 'updated_at'
        ]
    
    def get_progress_percentage(self, obj):
        if obj.total_records == 0:
            return 0
        return round((obj.processed_records / obj.total_records) * 100, 2)
