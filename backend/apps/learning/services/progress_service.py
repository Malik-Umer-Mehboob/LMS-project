from django.utils import timezone

from apps.courses.models import Lesson
from apps.learning.models import Enrollment, LessonProgress, Quiz


def recalculate_course_progress(enrollment_id):
    enrollment = Enrollment.objects.select_related("course").get(pk=enrollment_id)
    total = Lesson.objects.filter(module__course=enrollment.course).count()
    if total == 0:
        enrollment.progress_percent = 0
        enrollment.save(update_fields=["progress_percent"])
        return enrollment

    completed = LessonProgress.objects.filter(
        enrollment=enrollment, status="completed"
    ).count()
    pct = round(100 * completed / total)
    enrollment.progress_percent = pct
    enrollment.last_accessed_at = timezone.now()

    if pct >= 100 and not enrollment.completed_at:
        gating_failed = False
        for lesson in Lesson.objects.filter(module__course=enrollment.course, content_type="quiz"):
            try:
                quiz = lesson.quiz
            except Quiz.DoesNotExist:
                continue
            if quiz.is_gating:
                from apps.learning.models import QuizAttempt

                passed = QuizAttempt.objects.filter(
                    quiz=quiz, user=enrollment.user, passed=True
                ).exists()
                if not passed:
                    gating_failed = True
                    break
        if not gating_failed:
            enrollment.completed_at = timezone.now()
            from apps.certificates.tasks import generate_certificate_task

            try:
                generate_certificate_task.delay(str(enrollment.id))
            except Exception:
                generate_certificate_task(str(enrollment.id))

    enrollment.save()
    return enrollment
