from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel, UUIDModel


class ExternalLearningItem(UUIDModel, TimeStampedModel):
    TYPES = [
        ("course", "Course"), ("book", "Book"), ("certification", "Certification"),
        ("workshop", "Workshop"), ("project", "Project"), ("article", "Article"), ("other", "Other"),
    ]
    STATUSES = [("planned", "Planned"), ("in_progress", "In Progress"), ("completed", "Completed")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="external_learning")
    title = models.CharField(max_length=255)
    provider = models.CharField(max_length=200, blank=True)
    item_type = models.CharField(max_length=30, choices=TYPES, default="course")
    status = models.CharField(max_length=20, choices=STATUSES, default="planned")
    started_on = models.DateField(null=True, blank=True)
    completed_on = models.DateField(null=True, blank=True)
    url = models.URLField(blank=True)
    proof_url = models.CharField(max_length=500, blank=True)
    hours_spent = models.DecimalField(max_digits=6, decimal_places=1, null=True, blank=True)
    notes_markdown = models.TextField(blank=True)


class ExternalLearningSkill(models.Model):
    item = models.ForeignKey(ExternalLearningItem, on_delete=models.CASCADE, related_name="skills")
    skill = models.ForeignKey("skills.Skill", on_delete=models.CASCADE)
    level_gained = models.IntegerField()

    class Meta:
        unique_together = ("item", "skill")


class ExternalCertification(UUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="external_certs")
    name = models.CharField(max_length=255)
    issuer = models.CharField(max_length=200)
    issued_on = models.DateField()
    expires_on = models.DateField(null=True, blank=True)
    credential_id = models.CharField(max_length=200, blank=True)
    credential_url = models.URLField(blank=True)
    proof_file_url = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
