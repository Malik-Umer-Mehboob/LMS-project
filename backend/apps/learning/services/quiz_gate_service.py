from apps.courses.models import Lesson
from apps.learning.models import Enrollment, Quiz, QuizAttempt


def _ordered_lessons(course):
    lessons = []
    for module in course.modules.prefetch_related("lessons").order_by("display_order"):
        for lesson in module.lessons.order_by("display_order"):
            lessons.append(lesson)
    return lessons


def quiz_passed(user, quiz):
    return QuizAttempt.objects.filter(quiz=quiz, user=user, passed=True).exists()


def pending_gating_quizzes_before_lesson(enrollment, lesson):
    """Gating quizzes at or before this lesson in course order that are not yet passed."""
    course = enrollment.course
    ordered = _ordered_lessons(course)
    pending = []
    for l in ordered:
        if l.id == lesson.id:
            break
        if l.content_type != "quiz":
            continue
        try:
            quiz = l.quiz
        except Quiz.DoesNotExist:
            continue
        if quiz.is_gating and not quiz_passed(enrollment.user, quiz):
            pending.append({"lesson_id": str(l.id), "title": quiz.title or l.title})
    return pending


def can_mark_lesson_complete(enrollment, lesson):
    if lesson.content_type == "quiz":
        try:
            quiz = lesson.quiz
        except Quiz.DoesNotExist:
            return True, None
        if quiz.is_gating and not quiz_passed(enrollment.user, quiz):
            return False, "You must pass this quiz before marking the lesson complete."
        return True, None

    pending = pending_gating_quizzes_before_lesson(enrollment, lesson)
    if pending:
        titles = ", ".join(p["title"] for p in pending[:3])
        return False, f"Complete required quiz(s) first: {titles}"
    return True, None
