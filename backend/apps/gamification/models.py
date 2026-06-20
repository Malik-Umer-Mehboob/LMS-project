from django.conf import settings
from django.db import models

from apps.core.models import UUIDModel


class Badge(UUIDModel):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    icon_url = models.CharField(max_length=500, blank=True)
    criteria_json = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)


class UserBadge(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="badges_earned")
    badge = models.ForeignKey(Badge, on_delete=models.CASCADE)
    awarded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "badge")


class PointsLedger(UUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="points")
    points = models.IntegerField()
    reason_code = models.CharField(max_length=50)
    reference_type = models.CharField(max_length=50, blank=True)
    reference_id = models.CharField(max_length=100, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class DailyActivity(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="daily_activity")
    activity_date = models.DateField()
    minutes_active = models.IntegerField(default=0)

    class Meta:
        unique_together = ("user", "activity_date")


class Notification(UUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    type = models.CharField(max_length=50)
    title = models.CharField(max_length=255)
    body = models.TextField()
    link_url = models.CharField(max_length=500, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]


class AutoAssignmentRule(UUIDModel):
    name = models.CharField(max_length=200)
    condition_json = models.JSONField(default=dict)
    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE)
    due_days_from_assign = models.IntegerField(default=14)
    is_active = models.BooleanField(default=True)
