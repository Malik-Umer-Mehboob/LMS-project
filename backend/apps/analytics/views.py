from django.contrib.auth import get_user_model
from django.db.models import Avg, Count
from django.utils import timezone
from datetime import timedelta

from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdmin, AllowedEmailDomainPermission
from apps.core.models import AuditLog
from apps.courses.models import Course
from apps.gamification.models import DailyActivity
from apps.learning.models import Enrollment, LessonProgress
from apps.certificates.models import Certificate
from apps.skills.services.skill_gap_service import compute_gap

User = get_user_model()


class AnalyticsOverviewView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        if not IsAdmin().has_permission(request, self):
            return Response(status=403)
        total_users = User.objects.filter(deleted_at__isnull=True).count()
        week_ago = timezone.now().date() - timedelta(days=7)
        active_week = DailyActivity.objects.filter(activity_date__gte=week_ago).values("user").distinct().count()
        enrollments = Enrollment.objects.count()
        completed = Enrollment.objects.filter(completed_at__isnull=False).count()
        rate = round(100 * completed / enrollments) if enrollments else 0
        certs = Certificate.objects.count()
        return Response({
            "total_users": total_users,
            "active_this_week": active_week,
            "total_enrollments": enrollments,
            "completion_rate": rate,
            "certificates_issued": certs,
        })


class AuditLogsView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        if not IsAdmin().has_permission(request, self):
            return Response(status=403)
        logs = AuditLog.objects.select_related("user")[:50]
        return Response([{
            "action": l.action, "user": l.user.email if l.user else None,
            "entity_type": l.entity_type, "created_at": l.created_at,
        } for l in logs])
