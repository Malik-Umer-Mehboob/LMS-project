"""Phase 10: security headers + embed-friendly CSP for video providers."""

from django.http import JsonResponse

from apps.accounts.email_policy import email_domain_error_message, is_allowed_email


class EmailDomainAccessMiddleware:
    """
    DEPRECATED: This middleware ran before DRF/JWT authentication and therefore
    always saw request.user as anonymous for API endpoints.  Domain enforcement
    has been moved to AllowedEmailDomainPermission (apps.accounts.permissions),
    which executes after the JWT token is validated.

    This class is kept as a no-op so that existing MIDDLEWARE settings entries
    do not cause an ImportError.  It does nothing.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)


class SecurityHeadersMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response["X-Frame-Options"] = "SAMEORIGIN"
        response["X-Content-Type-Options"] = "nosniff"
        response["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response["Content-Security-Policy"] = (
            "frame-src 'self' https://www.youtube.com https://player.vimeo.com "
            "https://drive.google.com https://www.loom.com;"
        )
        return response
