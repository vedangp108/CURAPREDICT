"""
Django Admin Configuration for CuraPredict
Register models and customize admin interface
"""

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.utils.html import format_html
from .models import (
    Patient, PredictionLog, PredictionReport, AuditLog, Notification,
    MLModel, BatchPredictionJob
)

User = get_user_model()


# ═════════════════════════════════════════════════════════════════
# USER & AUTHENTICATION
# ═════════════════════════════════════════════════════════════════

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'role', 'is_verified', 'is_active', 'created_at')
    list_filter = ('role', 'is_active', 'is_verified', 'created_at')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    list_editable = ('is_active',)
    
    fieldsets = (
        ('Credentials', {'fields': ('username', 'email', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'phone_number', 'profile_picture')}),
        ('Medical Info', {'fields': ('role', 'license_number', 'specialization')}),
        ('Status', {'fields': ('is_active', 'is_verified', 'email_verified_at', 'is_active_medical')}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
    
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)


# ═════════════════════════════════════════════════════════════════
# PATIENT MANAGEMENT
# ═════════════════════════════════════════════════════════════════

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('patient_id', 'assigned_doctor', 'gender', 'get_age', 'created_at')
    list_filter = ('gender', 'created_at', 'assigned_doctor')
    search_fields = ('patient_id', 'medical_history')
    
    fieldsets = (
        ('Identification', {'fields': ('patient_id', 'user')}),
        ('Doctor Assignment', {'fields': ('assigned_doctor',)}),
        ('Demographics', {'fields': ('date_of_birth', 'gender')}),
        ('Medical Info', {'fields': ('medical_history', 'medication_list', 'allergies')}),
        ('Emergency Contact', {'fields': ('emergency_contact', 'emergency_contact_phone')}),
    )
    
    ordering = ('-created_at',)


# ═════════════════════════════════════════════════════════════════
# PREDICTION LOGS & REPORTING
# ═════════════════════════════════════════════════════════════════

@admin.register(PredictionLog)
class PredictionLogAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'patient', 'doctor', 'prediction_result',
        'get_probability_display', 'confidence_score', 'get_outlier_badge', 'created_at'
    )
    list_filter = (
        'prediction_result', 'confidence_score', 'is_outlier',
        'prediction_type', 'created_at', 'model_version'
    )
    search_fields = ('id', 'patient__patient_id', 'doctor__username')
    readonly_fields = (
        'id', 'created_at', 'updated_at', 'probability',
        'prediction_result', 'confidence_score'
    )
    
    fieldsets = (
        ('Prediction Info', {'fields': ('id', 'patient', 'doctor', 'prediction_type')}),
        ('Results', {
            'fields': (
                'prediction_result', 'probability', 'confidence_score',
                'risk_category', 'model_version', 'algorithm_type'
            )
        }),
        ('Features & Input', {'fields': ('features_json',), 'classes': ('collapse',)}),
        ('Anomaly Detection', {'fields': ('is_outlier', 'outlier_score')}),
        ('Explainability', {
            'fields': ('feature_importance', 'shap_values'),
            'classes': ('collapse',)
        }),
        ('Medical Review', {
            'fields': ('is_reviewed', 'reviewed_by', 'review_notes', 'reviewed_at')
        }),
        ('File Uploads', {
            'fields': ('dicom_file', 'image_file'),
            'classes': ('collapse',)
        }),
        ('Audit Trail', {
            'fields': ('ip_address', 'user_agent', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_probability_display(self, obj):
        """Display probability as percentage with color coding."""
        percentage = round(obj.probability * 100, 1)
        if obj.probability >= 0.7:
            color = '#dc2626'  # red
            level = 'Critical'
        elif obj.probability >= 0.4:
            color = '#f59e0b'  # amber
            level = 'Moderate'
        else:
            color = '#22c55e'  # green
            level = 'Low'
        
        return format_html(
            '<span style="color: {}; font-weight: bold;">{:.1f}% ({})</span>',
            color, percentage, level
        )
    
    get_probability_display.short_description = 'Probability'
    
    def get_outlier_badge(self, obj):
        """Display outlier status as badge."""
        if obj.is_outlier:
            return format_html(
                '<span style="background-color: #fca5a5; color: #991b1b; '
                'padding: 3px 8px; border-radius: 3px;">⚠️ Outlier</span>'
            )
        return format_html(
            '<span style="background-color: #d1fae5; color: #065f46; '
            'padding: 3px 8px; border-radius: 3px;">✓ Normal</span>'
        )
    
    get_outlier_badge.short_description = 'Outlier Status'


@admin.register(PredictionReport)
class PredictionReportAdmin(admin.ModelAdmin):
    list_display = ('id', 'prediction_log', 'generated_by', 'generated_at', 'shared_with_patient')
    list_filter = ('generated_at', 'shared_with_patient')
    search_fields = ('id', 'title', 'description')
    readonly_fields = ('id', 'generated_at')
    
    ordering = ('-generated_at',)


# ═════════════════════════════════════════════════════════════════
# AUDIT & NOTIFICATIONS
# ═════════════════════════════════════════════════════════════════

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'action', 'entity_type', 'ip_address', 'created_at')
    list_filter = ('action', 'entity_type', 'created_at')
    search_fields = ('user__username', 'entity_type', 'entity_id')
    readonly_fields = ('id', 'created_at')
    
    fieldsets = (
        ('Action', {'fields': ('id', 'user', 'action')}),
        ('Entity', {'fields': ('entity_type', 'entity_id')}),
        ('Changes', {'fields': ('old_values', 'new_values'), 'classes': ('collapse',)}),
        ('Request', {'fields': ('ip_address', 'user_agent', 'request_method', 'request_path')}),
        ('Timestamp', {'fields': ('created_at',)}),
    )
    
    ordering = ('-created_at',)
    
    def has_add_permission(self, request):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'title', 'notification_type', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('user__username', 'title', 'message')
    readonly_fields = ('id', 'created_at', 'read_at')
    
    fieldsets = (
        ('Notification', {'fields': ('id', 'user', 'title', 'message', 'notification_type')}),
        ('Related Entity', {'fields': ('related_model', 'related_id')}),
        ('Status', {'fields': ('is_read', 'created_at', 'read_at')}),
    )
    
    ordering = ('-created_at',)


# ═════════════════════════════════════════════════════════════════
# ML MODEL MANAGEMENT
# ═════════════════════════════════════════════════════════════════

@admin.register(MLModel)
class MLModelAdmin(admin.ModelAdmin):
    list_display = (
        'version', 'model_type', 'status', 'f1_score',
        'accuracy', 'deployed_at', 'created_at'
    )
    list_filter = ('status', 'model_type', 'deployed_at', 'created_at')
    search_fields = ('version', 'description')
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Model Info', {'fields': ('version', 'model_type', 'status', 'description')}),
        ('Performance Metrics', {
            'fields': ('accuracy', 'precision', 'recall', 'f1_score', 'auc_score')
        }),
        ('Files', {'fields': ('model_file', 'scaler_file')}),
        ('Training', {
            'fields': ('training_date', 'training_data_size', 'training_duration_minutes')
        }),
        ('Deployment', {'fields': ('deployed_at',)}),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
    
    ordering = ('-created_at',)


# ═════════════════════════════════════════════════════════════════
# BATCH PREDICTIONS
# ═════════════════════════════════════════════════════════════════

@admin.register(BatchPredictionJob)
class BatchPredictionJobAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'creator', 'title', 'status',
        'processed_records', 'total_records', 'created_at'
    )
    list_filter = ('status', 'created_at')
    search_fields = ('id', 'title', 'creator__username')
    readonly_fields = (
        'id', 'total_records', 'processed_records', 'failed_records',
        'execution_time_minutes', 'started_at', 'completed_at', 'created_at', 'updated_at'
    )
    
    fieldsets = (
        ('Job Info', {'fields': ('id', 'creator', 'title', 'description', 'status')}),
        ('Progress', {
            'fields': ('total_records', 'processed_records', 'failed_records'),
        }),
        ('Files', {
            'fields': ('input_file', 'output_file', 'error_log_file'),
            'classes': ('collapse',)
        }),
        ('Execution', {
            'fields': ('started_at', 'completed_at', 'execution_time_minutes'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {'fields': ('created_at', 'updated_at'), 'classes': ('collapse',)}),
    )
    
    ordering = ('-created_at',)


# ═════════════════════════════════════════════════════════════════
# ADMIN CUSTOMIZATION
# ═════════════════════════════════════════════════════════════════

admin.site.site_header = 'CuraPredict Administration'
admin.site.site_title = 'CuraPredict Admin'
admin.site.index_title = 'Welcome to CuraPredict Administration'
