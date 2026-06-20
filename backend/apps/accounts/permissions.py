from rest_framework import permissions

from apps.accounts.email_policy import email_domain_error_message, is_allowed_email


class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and (
            request.user.is_superuser or request.user.has_role("admin")
        )


class IsAdminOrSelf(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.user.is_superuser or request.user.has_role("admin"):
            return True
        return str(obj.id) == str(request.user.id)


class AllowedEmailDomainPermission(permissions.BasePermission):
    """
    DRF permission class that enforces the ALLOWED_EMAIL_DOMAINS setting.

    This runs *after* JWT authentication has resolved request.user, so it
    correctly sees authenticated users rather than AnonymousUser.
    Any authenticated user whose email domain is not in the allowed list
    receives a 403 with a DOMAIN_NOT_ALLOWED error code.
    """

    message = {
        "error": {
            "code": "DOMAIN_NOT_ALLOWED",
            "message": "",  # filled at runtime
            "details": {},
        }
    }

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            # Let IsAuthenticated (or other classes) handle the 401
            return True
        if not is_allowed_email(user.email):
            # Override message with the dynamic domain list
            self.message = {
                "error": {
                    "code": "DOMAIN_NOT_ALLOWED",
                    "message": email_domain_error_message(),
                    "details": {},
                }
            }
            return False
        return True
