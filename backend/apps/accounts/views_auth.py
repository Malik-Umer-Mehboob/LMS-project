from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from apps.accounts.permissions import AllowedEmailDomainPermission
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.email_policy import email_domain_error_message, is_allowed_email
from apps.accounts.models import Department, User
from apps.accounts.serializers import LoginSerializer, RegisterSerializer, UserSerializer
from apps.accounts.services import write_audit_log


class RegisterView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        write_audit_log(request, "register", "user", user.id, {"email": user.email})

        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data["email"]
        password = serializer.validated_data["password"]

        if not is_allowed_email(email):
            return Response(
                {
                    "error": {
                        "code": "DOMAIN_NOT_ALLOWED",
                        "message": email_domain_error_message(),
                        "details": {},
                    }
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        try:
            user = User.objects.get(email=email, deleted_at__isnull=True)
        except User.DoesNotExist:
            return Response(
                {"error": {"code": "INVALID_CREDENTIALS", "message": "Invalid email or password.", "details": {}}},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if not user.is_active or not user.check_password(password):
            return Response(
                {"error": {"code": "INVALID_CREDENTIALS", "message": "Invalid email or password.", "details": {}}},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        refresh = RefreshToken.for_user(user)
        write_audit_log(request, "login", "user", user.id)

        response = Response(
            {
                "access": str(refresh.access_token),
                "user": UserSerializer(user).data,
            }
        )
        response.set_cookie(
            key="refresh_token",
            value=str(refresh),
            httponly=True,
            samesite="Lax",
            max_age=7 * 24 * 3600,
            secure=not request.get_host().startswith("localhost"),
        )
        return response


class LogoutView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def post(self, request):
        refresh_token = request.COOKIES.get("refresh_token") or request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        write_audit_log(request, "logout", "user", request.user.id)
        response = Response({"detail": "Logged out."})
        response.delete_cookie("refresh_token")
        return response


class MeView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        return Response(UserSerializer(request.user).data)


class DepartmentListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        from apps.accounts.serializers import DepartmentSerializer

        deps = Department.objects.all()
        return Response(DepartmentSerializer(deps, many=True).data)
