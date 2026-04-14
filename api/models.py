from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator, MaxValueValidator, FileExtensionValidator
from django.utils import timezone
import uuid

# ═════════════════════════════════════════════════════════════════
# USER & AUTHENTICATION MODELS
# ═════════════════════════════════════════════════════════════════

class User(AbstractUser):
    """Extended user model with role-based access control and additional fields."""
    
    ROLE_CHOICES = (
        ('User', 'Patient/User'),
        ('Doctor', 'Medical Professional'),
        ('Admin', 'Administrator'),
    )
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='User')
    license_number = models.CharField(
        max_length=100, blank=True, null=True, 
        help_text="Medical license number for doctors"
    )
    specialization = models.CharField(
        max_length=100, blank=True, null=True,
        help_text="Medical specialization"
    )
    profile_picture = models.ImageField(
        upload_to='profile_pictures/', blank=True, null=True
    )
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    is_verified = models.BooleanField(default=False)
    email_verified_at = models.DateTimeField(blank=True, null=True)
    is_active_medical = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['role', 'is_active']),
            models.Index(fields=['license_number']),
        ]
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.role})"


# ═════════════════════════════════════════════════════════════════
# PATIENT & MEDICAL DATA MODELS
# ═════════════════════════════════════════════════════════════════

class Patient(models.Model):
    """Patient profile with anonymized identification."""
    
    GENDER_CHOICES = (
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    )
    
    patient_id = models.CharField(
        max_length=100, unique=True, 
        help_text="Anonymized ID for HIPAA compliance"
    )
    assigned_doctor = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='patients'
    )
    user = models.OneToOneField(
        User, on_delete=models.CASCADE, null=True, blank=True,
        related_name='patient_profile',
        help_text="Optional link to user account"
    )
    date_of_birth = models.DateField(blank=True, null=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True)
    medical_history = models.TextField(blank=True, null=True)
    medication_list = models.TextField(blank=True, null=True)
    allergies = models.TextField(blank=True, null=True)
    emergency_contact = models.CharField(max_length=100, blank=True)
    emergency_contact_phone = models.CharField(max_length=20, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['patient_id']),
            models.Index(fields=['assigned_doctor']),
        ]
    
    def __str__(self):
        return f"Patient {self.patient_id}"
    
    def get_age(self):
        """Calculate patient age from date of birth."""
        if self.date_of_birth:
            today = timezone.now().date()
            return today.year - self.date_of_birth.year - (
                (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
            )
        return None


class PredictionLog(models.Model):
    """Comprehensive logging of all predictions with model versioning and drift detection."""
    
    PREDICTION_CHOICES = (
        ('Benign', 'Benign'),
        ('Malignant', 'Malignant'),
    )
    
    CONFIDENCE_CHOICES = (
        ('High', 'High (>80%)'),
        ('Medium', 'Medium (50-80%)'),
        ('Low', 'Low (<50%)'),
    )
    
    PREDICTION_TYPE_CHOICES = (
        ('tabular', 'Tabular Data'),
        ('dicom', 'DICOM Image'),
        ('hybrid', 'Hybrid (Tabular + DICOM)'),
    )
    
    # Unique identifier
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Relations
    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, null=True, blank=True,
        related_name='predictions'
    )
    doctor = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='made_predictions'
    )
    reviewed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='reviewed_predictions'
    )
    
    # Input features
    features_json = models.JSONField(
        help_text="Stores exact inputs for Model Drift calculation"
    )
    prediction_type = models.CharField(
        max_length=10, choices=PREDICTION_TYPE_CHOICES, default='tabular'
    )
    
    # Prediction results
    prediction_result = models.CharField(max_length=50, choices=PREDICTION_CHOICES)
    probability = models.FloatField(
        validators=[MinValueValidator(0.0), MaxValueValidator(1.0)]
    )
    confidence_score = models.CharField(max_length=20, choices=CONFIDENCE_CHOICES)
    risk_category = models.CharField(max_length=50)
    
    # Model information
    model_version = models.CharField(max_length=20, default='1.0.0')
    algorithm_type = models.CharField(max_length=50, default='RandomForest')
    
    # Anomaly detection
    is_outlier = models.BooleanField(
        default=False, 
        help_text="Flagged by Isolation Forest for unusual patterns"
    )
    outlier_score = models.FloatField(null=True, blank=True)
    
    # Explainability
    feature_importance = models.JSONField(null=True, blank=True)
    shap_values = models.JSONField(null=True, blank=True)
    
    # Medical review
    is_reviewed = models.BooleanField(default=False)
    review_notes = models.TextField(blank=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    
    # File uploads (DICOM, images)
    dicom_file = models.FileField(
        upload_to='dicom_uploads/%Y/%m/%d/',
        blank=True, null=True,
        validators=[FileExtensionValidator(allowed_extensions=['dcm'])]
    )
    image_file = models.ImageField(
        upload_to='prediction_images/%Y/%m/%d/',
        blank=True, null=True
    )
    
    # Audit trail
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['patient', '-created_at']),
            models.Index(fields=['doctor', '-created_at']),
            models.Index(fields=['is_outlier']),
            models.Index(fields=['prediction_result']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"Prediction {self.id} - {self.prediction_result} ({self.created_at.strftime('%Y-%m-%d')})"


# ═════════════════════════════════════════════════════════════════
# REPORT & DOCUMENT MODELS
# ═════════════════════════════════════════════════════════════════

class PredictionReport(models.Model):
    """Generated reports from predictions - exportable as PDF/CSV."""
    
    FORMAT_CHOICES = (
        ('pdf', 'PDF'),
        ('csv', 'CSV'),
        ('json', 'JSON'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    prediction_log = models.OneToOneField(
        PredictionLog, on_delete=models.CASCADE, 
        related_name='report'
    )
    generated_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True
    )
    
    # Report content
    title = models.CharField(max_length=200)
    description = models.TextField()
    clinical_summary = models.TextField()
    recommendations = models.TextField()
    
    # Formats
    pdf_file = models.FileField(
        upload_to='reports/pdf/%Y/%m/%d/',
        blank=True, null=True
    )
    csv_file = models.FileField(
        upload_to='reports/csv/%Y/%m/%d/',
        blank=True, null=True
    )
    
    # Metadata
    generated_at = models.DateTimeField(auto_now_add=True)
    shared_with_patient = models.BooleanField(default=False)
    shared_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-generated_at']
    
    def __str__(self):
        return f"Report for Prediction {self.prediction_log.id}"


# ═════════════════════════════════════════════════════════════════
# AUDIT & NOTIFICATION MODELS
# ═════════════════════════════════════════════════════════════════

class AuditLog(models.Model):
    """Comprehensive audit trail for all system activities."""
    
    ACTION_CHOICES = (
        ('create', 'Create'),
        ('read', 'Read'),
        ('update', 'Update'),
        ('delete', 'Delete'),
        ('prediction', 'Prediction Made'),
        ('export', 'Data Export'),
        ('login', 'Login'),
        ('logout', 'Logout'),
        ('permission_change', 'Permission Change'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='audit_logs'
    )
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    entity_type = models.CharField(max_length=50)
    entity_id = models.CharField(max_length=100, blank=True)
    
    # Change tracking
    old_values = models.JSONField(null=True, blank=True)
    new_values = models.JSONField(null=True, blank=True)
    
    # Request information
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    request_method = models.CharField(max_length=10)
    request_path = models.CharField(max_length=255)
    
    # Timestamp
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['action']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.user} - {self.action} on {self.entity_type} at {self.created_at}"


class Notification(models.Model):
    """In-app notifications system."""
    
    TYPE_CHOICES = (
        ('info', 'Information'),
        ('warning', 'Warning'),
        ('error', 'Error'),
        ('success', 'Success'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='notifications'
    )
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='info')
    
    # Link to related entity
    related_model = models.CharField(max_length=50, blank=True)
    related_id = models.CharField(max_length=100, blank=True)
    
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at']),
            models.Index(fields=['is_read']),
        ]
    
    def __str__(self):
        return f"{self.user} - {self.title}"
    
    def mark_as_read(self):
        self.is_read = True
        self.read_at = timezone.now()
        self.save()


# ═════════════════════════════════════════════════════════════════
# ML MODEL MANAGEMENT
# ═════════════════════════════════════════════════════════════════

class MLModel(models.Model):
    """Track ML model versions and their performance metrics."""
    
    STATUS_CHOICES = (
        ('development', 'Development'),
        ('testing', 'Testing'),
        ('staging', 'Staging'),
        ('production', 'Production'),
        ('retired', 'Retired'),
    )
    
    version = models.CharField(max_length=20, unique=True)
    model_type = models.CharField(max_length=50, default='RandomForest')
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='development')
    
    # Performance metrics
    accuracy = models.FloatField(null=True, blank=True)
    precision = models.FloatField(null=True, blank=True)
    recall = models.FloatField(null=True, blank=True)
    f1_score = models.FloatField(null=True, blank=True)
    auc_score = models.FloatField(null=True, blank=True)
    
    # Model file
    model_file = models.FileField(upload_to='ml_models/')
    scaler_file = models.FileField(upload_to='ml_models/', blank=True, null=True)
    
    # Training info
    training_date = models.DateTimeField()
    training_data_size = models.IntegerField(null=True, blank=True)
    training_duration_minutes = models.FloatField(null=True, blank=True)
    
    # Deployment
    deployed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Model v{self.version} ({self.status})"


# ═════════════════════════════════════════════════════════════════
# BATCH PREDICTION
# ═════════════════════════════════════════════════════════════════

class BatchPredictionJob(models.Model):
    """Handle batch predictions for multiple records."""
    
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    )
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    creator = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='batch_jobs'
    )
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Input file
    input_file = models.FileField(upload_to='batch_jobs/input/%Y/%m/%d/')
    total_records = models.IntegerField(default=0)
    processed_records = models.IntegerField(default=0)
    failed_records = models.IntegerField(default=0)
    
    # Output files
    output_file = models.FileField(upload_to='batch_jobs/output/%Y/%m/%d/', blank=True, null=True)
    error_log_file = models.FileField(upload_to='batch_jobs/logs/%Y/%m/%d/', blank=True, null=True)
    
    # Execution info
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    execution_time_minutes = models.FloatField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Batch Job {self.id} - {self.status}"
