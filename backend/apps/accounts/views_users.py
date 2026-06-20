from django.db.models import Q
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.avatar import save_avatar
from apps.accounts.models import User
from apps.accounts.permissions import IsAdmin, IsAdminOrSelf, AllowedEmailDomainPermission
from apps.accounts.serializers import UserAdminSerializer, UserSerializer
from apps.accounts.services import write_audit_log


class UserListView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        qs = User.objects.filter(deleted_at__isnull=True).select_related("department").prefetch_related("roles__role")

        department_id = request.query_params.get("department_id")
        role = request.query_params.get("role")
        if department_id:
            qs = qs.filter(department_id=department_id)
        if role:
            qs = qs.filter(roles__role__name=role)

        page = int(request.query_params.get("page", 1))
        page_size = 20
        start = (page - 1) * page_size
        end = start + page_size
        total = qs.count()
        users = qs[start:end]

        return Response(
            {
                "count": total,
                "page": page,
                "page_size": page_size,
                "results": UserSerializer(users, many=True).data,
            }
        )


class UserDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdminOrSelf]

    def get_object(self, pk):
        return User.objects.select_related("department").prefetch_related("roles__role").get(
            pk=pk, deleted_at__isnull=True
        )

    def get(self, request, pk):
        try:
            user = self.get_object(pk)
        except User.DoesNotExist:
            return Response(
                {"error": {"code": "NOT_FOUND", "message": "User not found.", "details": {}}},
                status=status.HTTP_404_NOT_FOUND,
            )
        self.check_object_permissions(request, user)
        return Response(UserSerializer(user).data)

    def patch(self, request, pk):
        if not (request.user.is_superuser or request.user.has_role("admin")):
            return Response(
                {"error": {"code": "FORBIDDEN", "message": "Admin access required.", "details": {}}},
                status=status.HTTP_403_FORBIDDEN,
            )
        try:
            user = self.get_object(pk)
        except User.DoesNotExist:
            return Response(
                {"error": {"code": "NOT_FOUND", "message": "User not found.", "details": {}}},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = UserAdminSerializer(user, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        old_roles = user.role_names
        user = serializer.save()
        if "roles" in request.data and set(old_roles) != set(user.role_names):
            write_audit_log(
                request,
                "role_change",
                "user",
                user.id,
                {"old_roles": old_roles, "new_roles": user.role_names},
            )
        return Response(UserSerializer(user).data)


class AvatarUploadView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        file = request.FILES.get("avatar") or request.FILES.get("file")
        if not file:
            return Response(
                {"error": {"code": "VALIDATION", "message": "No file uploaded.", "details": {}}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            url = save_avatar(request.user, file)
        except ValueError as e:
            return Response(
                {"error": {"code": "VALIDATION", "message": str(e), "details": {}}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response({"avatar_url": url, "user": UserSerializer(request.user).data})
