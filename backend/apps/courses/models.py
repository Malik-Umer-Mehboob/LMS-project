from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel, UUIDModel


class Track(UUIDModel):
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True)
    cover_image_url = models.CharField(max_length=500, blank=True)
    target_job_role = models.ForeignKey(
        "skills.JobRole", on_delete=models.SET_NULL, null=True, blank=True, related_name="tracks"
    )
    is_published = models.BooleanField(default=False)
    display_order = models.IntegerField(default=0)

    class Meta:
        ordering = ["display_order"]


class Course(UUIDModel, TimeStampedModel):
    DIFFICULTY = [("beginner", "Beginner"), ("intermediate", "Intermediate"), ("advanced", "Advanced")]

    track = models.ForeignKey(Track, on_delete=models.SET_NULL, null=True, blank=True, related_name="courses")
    title = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    summary = models.TextField(blank=True)
    description_markdown = models.TextField(blank=True)
    cover_image_url = models.CharField(max_length=500, blank=True)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY, default="beginner")
    estimated_minutes = models.IntegerField(default=60)
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="taught_courses"
    )
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    search_vector = models.TextField(blank=True)  # denormalized for simple search

    class Meta:
        ordering = ["title"]


class CourseSkill(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="course_skills")
    skill = models.ForeignKey("skills.Skill", on_delete=models.CASCADE)
    level_taught = models.IntegerField(default=3)

    class Meta:
        unique_together = ("course", "skill")


class CoursePrerequisite(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="prerequisites")
    prerequisite_course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="required_for")

    class Meta:
        unique_together = ("course", "prerequisite_course")


class Module(UUIDModel):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="modules")
    title = models.CharField(max_length=255)
    display_order = models.IntegerField(default=0)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["display_order"]


class Lesson(UUIDModel):
    CONTENT_TYPES = [
        ("video", "Video"),
        ("article", "Article"),
        ("quiz", "Quiz"),
        ("assignment", "Assignment"),
    ]
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=255)
    display_order = models.IntegerField(default=0)
    content_type = models.CharField(max_length=20, choices=CONTENT_TYPES)
    duration_minutes = models.IntegerField(default=10)
    is_preview = models.BooleanField(default=False)

    class Meta:
        ordering = ["display_order"]


class LessonContentVideo(models.Model):
    PROVIDERS = [
        ("youtube", "YouTube"),
        ("vimeo", "Vimeo"),
        ("gdrive", "Google Drive"),
        ("loom", "Loom"),
        ("direct", "Direct"),
        ("other", "Other"),
    ]
    lesson = models.OneToOneField(Lesson, on_delete=models.CASCADE, primary_key=True, related_name="video")
    source_url = models.URLField(max_length=500)
    provider = models.CharField(max_length=20, choices=PROVIDERS)
    external_video_id = models.CharField(max_length=100, blank=True)
    embed_url = models.URLField(max_length=500)
    thumbnail_url = models.URLField(max_length=500, blank=True)
    duration_seconds = models.IntegerField(null=True, blank=True)
    supports_progress_tracking = models.BooleanField(default=False)
    transcript_markdown = models.TextField(blank=True)


class LessonContentArticle(models.Model):
    lesson = models.OneToOneField(Lesson, on_delete=models.CASCADE, primary_key=True, related_name="article")
    body_markdown = models.TextField()
