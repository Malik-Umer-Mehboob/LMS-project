from pathlib import Path

from django.conf import settings
from django.http import FileResponse
from rest_framework.permissions import AllowAny, IsAuthenticated
from apps.accounts.permissions import AllowedEmailDomainPermission
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.certificates.models import Certificate


class MyCertificatesView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        certs = Certificate.objects.filter(user=request.user).select_related("course")
        return Response([{
            "id": str(c.id), "serial_number": c.serial_number, "course_title": c.course.title,
            "issued_at": c.issued_at, "verify_url": f"/verify/{c.serial_number}",
        } for c in certs])


class CertificateDownloadView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request, pk):
        cert = Certificate.objects.select_related("user", "course").get(pk=pk)
        user = request.user
        if not (cert.user_id == user.id or user.has_role("admin") or cert.user.manager_id == user.id):
            return Response(status=403)
        path = settings.STORAGE_PATH / cert.pdf_path
        if not path.exists():
            from apps.certificates.tasks import generate_certificate
            generate_certificate(str(cert.enrollment_id))
            path = settings.STORAGE_PATH / cert.pdf_path
        if path.exists():
            return FileResponse(open(path, "rb"), content_type="application/pdf", filename=f"{cert.serial_number}.pdf")
        return Response(status=404)


class VerifyView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, serial):
        cert = Certificate.objects.filter(serial_number=serial).select_related("user", "course").first()
        if not cert:
            return Response({"is_valid": False, "message": "Certificate not found"})
        return Response({
            "holder_name": cert.user.full_name,
            "course_title": cert.course.title,
            "issued_at": cert.issued_at,
            "is_valid": cert.revoked_at is None,
            "revoked_at": cert.revoked_at,
        })
