"""
Custom middleware for CuraPredict - Advanced error handling, logging, and monitoring.
"""

import json
import logging
import time
from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from django.db import connection
from django.conf import settings

logger = logging.getLogger(__name__)
performance_logger = logging.getLogger('performance')


class RequestLoggingMiddleware(MiddlewareMixin):
    """
    Logs all incoming requests with detailed information including:
    - Request method, path, and query parameters
    - User and authentication status
    - Request/response times
    - Response status codes
    """

    def process_request(self, request):
        request.start_time = time.time()
        request.query_count = len(connection.queries)
        
        # Log request details
        log_data = {
            'event': 'request_received',
            'method': request.method,
            'path': request.path,
            'query_string': request.GET.urlencode() if request.GET else '',
            'user': str(request.user),
            'ip_address': self.get_client_ip(request),
            'user_agent': request.META.get('HTTP_USER_AGENT', ''),
        }
        logger.info(json.dumps(log_data))
        return None

    def process_response(self, request, response):
        if hasattr(request, 'start_time'):
            duration = time.time() - request.start_time
            db_queries = len(connection.queries) - request.query_count
            
            log_data = {
                'event': 'request_completed',
                'method': request.method,
                'path': request.path,
                'status_code': response.status_code,
                'duration_ms': round(duration * 1000, 2),
                'db_queries': db_queries,
                'user': str(request.user),
                'ip_address': self.get_client_ip(request),
            }
            
            if duration > 1.0:  # Log slow requests
                performance_logger.warning(json.dumps(log_data))
            else:
                logger.info(json.dumps(log_data))
        
        return response

    @staticmethod
    def get_client_ip(request):
        """Get client IP from request, accounting for proxies."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')


class ErrorHandlingMiddleware(MiddlewareMixin):
    """
    Centralized error handling middleware to catch and log unhandled exceptions,
    converting them to appropriate JSON responses.
    """

    def process_exception(self, request, exception):
        """Handle uncaught exceptions."""
        
        # Log the error
        error_log = {
            'event': 'exception_occurred',
            'exception_type': exception.__class__.__name__,
            'exception_message': str(exception),
            'method': request.method,
            'path': request.path,
            'user': str(request.user),
            'ip_address': RequestLoggingMiddleware.get_client_ip(request),
        }
        logger.error(json.dumps(error_log), exc_info=True)
        
        # Return appropriate response based on environment
        if settings.DEBUG:
            # In development, return detailed error info
            status_code = 500
            response_data = {
                'error': str(exception),
                'type': exception.__class__.__name__,
                'detail': 'Internal Server Error',
            }
        else:
            # In production, keep error details private
            status_code = 500
            response_data = {
                'error': 'An unexpected error occurred. Please try again later.',
                'detail': 'Internal Server Error',
            }
        
        return JsonResponse(response_data, status=status_code)


class SecurityHeadersMiddleware(MiddlewareMixin):
    """
    Adds security headers to all responses for enhanced protection.
    """

    def process_response(self, request, response):
        # Prevent MIME-type sniffing
        response['X-Content-Type-Options'] = 'nosniff'
        
        # Enable XSS protection
        response['X-XSS-Protection'] = '1; mode=block'
        
        # Prevent clickjacking
        response['X-Frame-Options'] = 'DENY'
        
        # Control referrer information
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        # Feature Policy/Permissions Policy
        response['Permissions-Policy'] = 'camera=(), microphone=(), geolocation=()'
        
        return response
