from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel, UUIDModel


class SkillCategory(UUIDModel):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    display_order = models.IntegerField(default=0)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self):
        return self.name


class Skill(UUIDModel, TimeStampedModel):
    name = models.CharField(max_length=150)
    slug = models.SlugField(unique=True)
    category = models.ForeignKey(SkillCategory, on_delete=models.CASCADE, related_name="skills")
    description = models.TextField(blank=True)
    icon_name = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class JobRole(UUIDModel):
    name = models.CharField(max_length=150)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class RoleSkillRequirement(UUIDModel):
    job_role = models.ForeignKey(JobRole, on_delete=models.CASCADE, related_name="requirements")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="role_requirements")
    required_level = models.IntegerField()  # 1-5
    weight = models.FloatField(default=1.0)

    class Meta:
        unique_together = ("job_role", "skill")

    def __str__(self):
        return f"{self.job_role.name} — {self.skill.name} @ {self.required_level}"


class UserSkill(UUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="user_skills")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name="user_skills")
    self_rated_level = models.IntegerField()
    verified_level = models.IntegerField(null=True, blank=True)
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_skills",
    )
    verified_at = models.DateTimeField(null=True, blank=True)
    last_updated = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "skill")
