from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is not None:
        error_code = getattr(exc, "default_code", "error")
        if hasattr(exc, "detail"):
            if isinstance(exc.detail, dict):
                message = next(iter(exc.detail.values()), str(exc.detail))
                if isinstance(message, list):
                    message = message[0] if message else str(exc.detail)
            elif isinstance(exc.detail, list):
                message = exc.detail[0] if exc.detail else "An error occurred"
            else:
                message = str(exc.detail)
        else:
            message = str(exc)

        response.data = {
            "error": {
                "code": str(error_code).upper(),
                "message": str(message),
                "details": response.data if isinstance(response.data, dict) else {},
            }
        }
    return response
