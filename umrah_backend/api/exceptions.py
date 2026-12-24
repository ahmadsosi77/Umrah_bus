from rest_framework import exceptions, status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def api_exception_handler(exc, context):
    response = exception_handler(exc, context)
    request = context.get("request")

    if isinstance(exc, exceptions.ValidationError):
        code = "VALIDATION_ERROR"
        message = "Invalid input."
        fields = response.data if response is not None else {}
        response_status = response.status_code if response is not None else status.HTTP_400_BAD_REQUEST
    elif isinstance(exc, exceptions.NotAuthenticated):
        code, message, fields = "AUTHENTICATION_REQUIRED", "Authentication is required.", {}
        response_status = status.HTTP_401_UNAUTHORIZED
    elif isinstance(exc, exceptions.AuthenticationFailed):
        code, message, fields = "AUTHENTICATION_FAILED", "Authentication failed.", {}
        response_status = status.HTTP_401_UNAUTHORIZED
    elif isinstance(exc, exceptions.AuthenticationFailed):
        code, message, fields = "AUTHENTICATION_FAILED", "Authentication failed.", {}
        response_status = status.HTTP_401_UNAUTHORIZED
    elif isinstance(exc, exceptions.PermissionDenied):
        code, message, fields = "PERMISSION_DENIED", "You do not have permission to perform this action.", {}
        response_status = status.HTTP_403_FORBIDDEN
    elif isinstance(exc, exceptions.NotFound):
        code, message, fields = "NOT_FOUND", "The requested resource was not found.", {}
        response_status = status.HTTP_404_NOT_FOUND
    elif response is not None and response.status_code < 500:
        code, message, fields = "REQUEST_ERROR", "The request could not be completed.", {}
        response_status = response.status_code
    else:
        code, message, fields = "INTERNAL_ERROR", "An unexpected error occurred.", {}
        response_status = status.HTTP_500_INTERNAL_SERVER_ERROR

    return Response(
        {
            "success": False,
            "code": code,
            "message": message,
            "fields": fields,
            "request_id": getattr(request, "request_id", None),
        },
        status=response_status,
        headers=getattr(response, "headers", None),
    )
