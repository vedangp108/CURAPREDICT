"""
Utility functions for CuraPredict - Report generation, notifications, file handling, etc.
"""

import io
import json
import logging
from datetime import datetime
from typing import Dict, List, Any
from django.template.loader import render_to_string
from django.core.files.base import ContentFile
from django.utils import timezone
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
import csv

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generate clinical reports in various formats (PDF, CSV, JSON)."""
    
    @staticmethod
    def generate_pdf_report(prediction_log, report) -> bytes:
        """
        Generate PDF report from prediction log.
        
        Args:
            prediction_log: PredictionLog instance
            report: PredictionReport instance
            
        Returns:
            bytes: PDF file content
        """
        try:
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter,
                                  rightMargin=0.75*inch, leftMargin=0.75*inch,
                                  topMargin=1*inch, bottomMargin=0.75*inch)
            
            story = []
            styles = getSampleStyleSheet()
            
            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                textColor=colors.HexColor('#0f766e'),
                spaceAfter=30,
                alignment=1  # Center
            )
            
            # Title
            title = Paragraph("CuraPredict Clinical Report", title_style)
            story.append(title)
            
            # Report Header
            header_data = [
                ['Report Generated:', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
                ['Patient ID:', prediction_log.patient.patient_id if prediction_log.patient else 'N/A'],
                ['Doctor:', prediction_log.doctor.get_full_name() if prediction_log.doctor else 'N/A'],
                ['Model Version:', prediction_log.model_version],
            ]
            
            header_table = Table(header_data, colWidths=[2*inch, 4*inch])
            header_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f0f9f8')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ]))
            
            story.append(header_table)
            story.append(Spacer(1, 0.5*inch))
            
            # Prediction Results
            story.append(Paragraph("PREDICTION RESULTS", styles['Heading2']))
            
            results_data = [
                ['Prediction:', prediction_log.prediction_result],
                ['Probability:', f"{prediction_log.probability:.2%}"],
                ['Confidence:', prediction_log.confidence_score],
                ['Risk Category:', prediction_log.risk_category],
                ['Outlier Status:', 'Yes' if prediction_log.is_outlier else 'No'],
            ]
            
            results_table = Table(results_data, colWidths=[2*inch, 4*inch])
            results_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#e0f2f1')),
                ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f9f8')]),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ]))
            
            story.append(results_table)
            story.append(Spacer(1, 0.3*inch))
            
            # Clinical Summary
            if report:
                story.append(Paragraph("CLINICAL SUMMARY", styles['Heading2']))
                story.append(Paragraph(report.clinical_summary, styles['BodyText']))
                story.append(Spacer(1, 0.2*inch))
                
                # Recommendations
                story.append(Paragraph("RECOMMENDATIONS", styles['Heading2']))
                story.append(Paragraph(report.recommendations, styles['BodyText']))
            
            # Build PDF
            doc.build(story)
            buffer.seek(0)
            return buffer.getvalue()
            
        except Exception as e:
            logger.error(f"Error generating PDF report: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    def generate_csv_report(predictions: List) -> bytes:
        """
        Generate CSV report from multiple predictions.
        
        Args:
            predictions: List of PredictionLog instances
            
        Returns:
            bytes: CSV file content
        """
        try:
            output = io.StringIO()
            writer = csv.writer(output)
            
            # Headers
            headers = [
                'Prediction ID', 'Patient ID', 'Doctor', 'Prediction Result',
                'Probability', 'Confidence', 'Risk Category', 'Is Outlier',
                'Model Version', 'Timestamp'
            ]
            writer.writerow(headers)
            
            # Data rows
            for pred in predictions:
                writer.writerow([
                    str(pred.id),
                    pred.patient.patient_id if pred.patient else '',
                    pred.doctor.get_full_name() if pred.doctor else '',
                    pred.prediction_result,
                    round(pred.probability, 4),
                    pred.confidence_score,
                    pred.risk_category,
                    'Yes' if pred.is_outlier else 'No',
                    pred.model_version,
                    pred.created_at.isoformat(),
                ])
            
            return output.getvalue().encode('utf-8')
            
        except Exception as e:
            logger.error(f"Error generating CSV report: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    def generate_json_report(prediction_log) -> str:
        """
        Generate JSON report from prediction.
        
        Args:
            prediction_log: PredictionLog instance
            
        Returns:
            str: JSON string
        """
        data = {
            'prediction_id': str(prediction_log.id),
            'patient_id': prediction_log.patient.patient_id if prediction_log.patient else None,
            'doctor': prediction_log.doctor.get_full_name() if prediction_log.doctor else None,
            'prediction_result': prediction_log.prediction_result,
            'probability': round(prediction_log.probability, 4),
            'confidence_score': prediction_log.confidence_score,
            'risk_category': prediction_log.risk_category,
            'is_outlier': prediction_log.is_outlier,
            'model_version': prediction_log.model_version,
            'features': prediction_log.features_json,
            'feature_importance': prediction_log.feature_importance,
            'timestamp': prediction_log.created_at.isoformat(),
        }
        return json.dumps(data, indent=2)


class NotificationService:
    """Service for managing in-app notifications."""
    
    @staticmethod
    def create_notification(
        user: 'User',
        title: str,
        message: str,
        notification_type: str = 'info',
        related_model: str = None,
        related_id: str = None
    ) -> 'Notification':
        """
        Create a notification for a user.
        
        Args:
            user: User instance
            title: Notification title
            message: Notification message
            notification_type: Type of notification (info, warning, error, success)
            related_model: Related model type
            related_id: Related model ID
            
        Returns:
            Notification instance
        """
        from .models import Notification
        
        notification = Notification.objects.create(
            user=user,
            title=title,
            message=message,
            notification_type=notification_type,
            related_model=related_model,
            related_id=related_id,
        )
        logger.info(f"Notification created for user {user.username}: {title}")
        return notification
    
    @staticmethod
    def notify_prediction_complete(prediction_log: 'PredictionLog') -> None:
        """Notify doctors when a prediction is made."""
        if prediction_log.doctor:
            NotificationService.create_notification(
                user=prediction_log.doctor,
                title="New Prediction Available",
                message=f"A new {prediction_log.prediction_result} prediction has been made.",
                notification_type='info',
                related_model='PredictionLog',
                related_id=str(prediction_log.id),
            )
    
    @staticmethod
    def notify_outlier_detected(prediction_log: 'PredictionLog') -> None:
        """Notify when anomaly/outlier is detected."""
        if prediction_log.doctor:
            NotificationService.create_notification(
                user=prediction_log.doctor,
                title="⚠️ Anomaly Detected",
                message="An unusual prediction pattern has been detected. Please review.",
                notification_type='warning',
                related_model='PredictionLog',
                related_id=str(prediction_log.id),
            )
    
    @staticmethod
    def notify_batch_job_complete(batch_job: 'BatchPredictionJob') -> None:
        """Notify when batch prediction job completes."""
        if batch_job.creator:
            message = f"Batch job processed {batch_job.processed_records}/{batch_job.total_records} records."
            NotificationService.create_notification(
                user=batch_job.creator,
                title="Batch Job Completed",
                message=message,
                notification_type='success',
                related_model='BatchPredictionJob',
                related_id=str(batch_job.id),
            )


class AuditService:
    """Service for managing audit logs."""
    
    @staticmethod
    def log_action(
        user: 'User',
        action: str,
        entity_type: str,
        entity_id: str = '',
        old_values: Dict = None,
        new_values: Dict = None,
        request=None
    ) -> 'AuditLog':
        """
        Log an action to audit trail.
        
        Args:
            user: User performing action
            action: Action type
            entity_type: Type of entity affected
            entity_id: ID of entity
            old_values: Previous values
            new_values: New values
            request: HTTP request object
            
        Returns:
            AuditLog instance
        """
        from .models import AuditLog
        from .middleware import RequestLoggingMiddleware
        
        ip_address = None
        user_agent = ''
        request_method = 'N/A'
        request_path = 'N/A'
        
        if request:
            ip_address = RequestLoggingMiddleware.get_client_ip(request)
            user_agent = request.META.get('HTTP_USER_AGENT', '')
            request_method = request.method
            request_path = request.path
        
        audit_log = AuditLog.objects.create(
            user=user,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            old_values=old_values,
            new_values=new_values,
            ip_address=ip_address or '0.0.0.0',
            user_agent=user_agent,
            request_method=request_method,
            request_path=request_path,
        )
        
        logger.info(
            f"Audit: {user.username} - {action} on {entity_type} ({entity_id})"
        )
        return audit_log


class CacheService:
    """Service for caching operations."""
    
    @staticmethod
    def get_cached_prediction(prediction_id: str):
        """Get cached prediction results."""
        from django.core.cache import cache
        return cache.get(f"prediction:{prediction_id}")
    
    @staticmethod
    def set_cached_prediction(prediction_id: str, data: Dict, timeout: int = 300):
        """Cache prediction results."""
        from django.core.cache import cache
        cache.set(f"prediction:{prediction_id}", data, timeout)
    
    @staticmethod
    def invalidate_prediction_cache(prediction_id: str):
        """Invalidate prediction cache."""
        from django.core.cache import cache
        cache.delete(f"prediction:{prediction_id}")
    
    @staticmethod
    def get_user_predictions_cache(user_id: str):
        """Get cached user predictions list."""
        from django.core.cache import cache
        return cache.get(f"user_predictions:{user_id}")
    
    @staticmethod
    def set_user_predictions_cache(user_id: str, data: List, timeout: int = 600):
        """Cache user predictions list."""
        from django.core.cache import cache
        cache.set(f"user_predictions:{user_id}", data, timeout)
