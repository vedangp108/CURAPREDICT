"""
Custom exception handlers and validation for CuraPredict API.
"""

from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import APIException
import logging

logger = logging.getLogger(__name__)


class APIException(APIException):
    """Base exception for CuraPredict API."""
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_detail = 'A server error occurred.'
    default_code = 'error'


class ValidationError(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = 'Invalid input provided.'
    default_code = 'validation_error'


class AuthenticationError(APIException):
    status_code = status.HTTP_401_UNAUTHORIZED
    default_detail = 'Authentication failed.'
    default_code = 'authentication_error'


class PermissionDeniedError(APIException):
    status_code = status.HTTP_403_FORBIDDEN
    default_detail = 'You do not have permission to perform this action.'
    default_code = 'permission_denied'


class ResourceNotFoundError(APIException):
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = 'The requested resource was not found.'
    default_code = 'not_found'


class RateLimitError(APIException):
    status_code = status.HTTP_429_TOO_MANY_REQUESTS
    default_detail = 'Request limit exceeded. Please try again later.'
    default_code = 'rate_limit_exceeded'


class MLModelError(APIException):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE
    default_detail = 'ML model service is currently unavailable.'
    default_code = 'ml_service_unavailable'


def custom_exception_handler(exc, context):
    """
    Custom exception handler for DRF that provides consistent error responses
    and logs exceptions appropriately.
    """
    
    # Log the exception
    logger.error(
        f"Exception in {context.get('view').__class__.__name__}: {exc}",
        exc_info=True,
        extra={
            'exception_type': exc.__class__.__name__,
            'request_method': context.get('request').method,
            'request_path': context.get('request').path,
        }
    )
    
    # Get the standard REST framework response
    from rest_framework.views import exception_handler
    response = exception_handler(exc, context)
    
    # Add custom fields to the response
    if response is not None:
        response.data = {
            'error': response.data.get('detail', 'An error occurred'),
            'code': response.data.get('code', 'error'),
            'status': response.status_code,
        }
    
    return response


class FeatureInputValidator:
    """Validates ML feature inputs for security and correctness."""
    
    FEATURE_CONSTRAINTS = {
        'radius_mean': (5.0, 35.0),
        'texture_mean': (9.0, 40.0),
        'perimeter_mean': (40.0, 200.0),
        'area_mean': (150.0, 2800.0),
        'smoothness_mean': (0.05, 0.17),
    }
    
    @classmethod
    def validate(cls, data):
        """
        Validate feature inputs against physiological constraints.
        
        Args:
            data: Dictionary containing feature values
            
        Returns:
            Tuple: (is_valid, errors_list)
        """
        errors = []
        
        for feature, (min_val, max_val) in cls.FEATURE_CONSTRAINTS.items():
            if feature not in data:
                errors.append(f"Missing required field: {feature}")
                continue
            
            try:
                value = float(data[feature])
                
                if value < 0:
                    errors.append(f"{feature}: Value cannot be negative")
                elif value < min_val or value > max_val:
                    errors.append(
                        f"{feature}: Value {value} is outside expected range [{min_val}, {max_val}]"
                    )
            except (TypeError, ValueError):
                errors.append(f"{feature}: Must be a numeric value")
        
        return len(errors) == 0, errors
