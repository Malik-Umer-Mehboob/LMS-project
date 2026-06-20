from django.conf import settings
from django.db import models

from apps.core.models import UUIDModel


class Enrollment(UUIDModel):
    SOURCES = [("self", "Self"), ("assigned", "Assigned"), ("auto", "Auto")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="enrollments")
    enrolled_at = models.DateTimeField(auto_now_add=True)
    enrolled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="enrollments_created"
    )
    enrollment_source = models.CharField(max_length=20, choices=SOURCES, default="self")
    due_date = models.DateField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    progress_percent = models.IntegerField(default=0)
    last_accessed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ("user", "course")


class LessonProgress(UUIDModel):
    STATUSES = [("not_started", "Not Started"), ("in_progress", "In Progress"), ("completed", "Completed")]
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name="lesson_progress")
    lesson = models.ForeignKey("courses.Lesson", on_delete=models.CASCADE)
    status = models.CharField(max_length=20, choices=STATUSES, default="not_started")
    completed_at = models.DateTimeField(null=True, blank=True)
    seconds_watched = models.IntegerField(default=0)
    last_position_seconds = models.IntegerField(default=0)
    completion_method = models.CharField(max_length=20, null=True, blank=True)

    class Meta:
        unique_together = ("enrollment", "lesson")


class Quiz(models.Model):
    lesson = models.OneToOneField("courses.Lesson", on_delete=models.CASCADE, primary_key=True, related_name="quiz")
    title = models.CharField(max_length=255)
    pass_threshold_percent = models.IntegerField(default=70)
    max_attempts = models.IntegerField(null=True, blank=True)
    shuffle_questions = models.BooleanField(default=False)
    is_gating = models.BooleanField(default=True)


class Question(UUIDModel):
    TYPES = [("single", "Single"), ("multi", "Multi"), ("short_answer", "Short Answer")]
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    display_order = models.IntegerField(default=0)
    question_text = models.TextField()
    question_type = models.CharField(max_length=20, choices=TYPES, default="single")
    points = models.IntegerField(default=1)
    explanation = models.TextField(blank=True)

    class Meta:
        ordering = ["display_order"]


class QuestionOption(UUIDModel):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="options")
    option_text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)
    display_order = models.IntegerField(default=0)

    class Meta:
        ordering = ["display_order"]


class QuizAttempt(UUIDModel):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="attempts")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    score_percent = models.IntegerField(null=True, blank=True)
    passed = models.BooleanField(null=True, blank=True)
    answers_json = models.JSONField(default=dict)


class Assignment(models.Model):
    SUBMISSION_TYPES = [("text", "Text"), ("file", "File"), ("url", "URL")]
    lesson = models.OneToOneField("courses.Lesson", on_delete=models.CASCADE, primary_key=True, related_name="assignment")
    title = models.CharField(max_length=255)
    instructions_markdown = models.TextField()
    submission_type = models.CharField(max_length=20, choices=SUBMISSION_TYPES, default="text")
    max_score = models.IntegerField(default=100)


class CourseNote(UUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="course_notes")
    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="notes")
    body = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("user", "course")


class CourseTodo(UUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="course_todos")
    course = models.ForeignKey("courses.Course", on_delete=models.CASCADE, related_name="todos")
    text = models.CharField(max_length=500)
    is_done = models.BooleanField(default=False)
    display_order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_order", "created_at"]


class Submission(UUIDModel):
    STATUSES = [("submitted", "Submitted"), ("graded", "Graded"), ("returned", "Returned")]
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name="submissions")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="submissions")
    submitted_at = models.DateTimeField(auto_now_add=True)
    content_text = models.TextField(blank=True)
    file_url = models.CharField(max_length=500, blank=True)
    url = models.URLField(blank=True)
    status = models.CharField(max_length=20, choices=STATUSES, default="submitted")
    score = models.IntegerField(null=True, blank=True)
    feedback_markdown = models.TextField(blank=True)
    graded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="graded_submissions"
    )
    graded_at = models.DateTimeField(null=True, blank=True)
    display_filename = models.CharField(max_length=255, blank=True)
