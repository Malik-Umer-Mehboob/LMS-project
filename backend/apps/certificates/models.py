from django.conf import settings
from django.db import models

from apps.core.models import UUIDModel


class Certificate(UUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="certificates")
    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE)
    enrollment = models.ForeignKey("learning.Enrollment", on_delete=models.CASCADE)
    serial_number = models.CharField(max_length=50, unique=True)
    issued_at = models.DateTimeField(auto_now_add=True)
    pdf_path = models.CharField(max_length=500)
    revoked_at = models.DateTimeField(null=True, blank=True)
    revoke_reason = models.TextField(blank=True)
