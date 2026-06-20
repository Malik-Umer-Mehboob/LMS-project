from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.db.models import Sum

from apps.gamification.models import Badge, DailyActivity, Notification, PointsLedger, UserBadge
from apps.learning.models import Enrollment, LessonProgress, QuizAttempt
from apps.external.models import ExternalLearningItem

User = get_user_model()

POINTS = {
    "lesson_complete": 10,
    "course_complete": 50,
    "certificate": 100,
    "external_complete": 25,
    "daily_active": 5,
    "streak_7": 50,
}


def award_points(user_id, points, reason_code, reference_type="", reference_id=""):
    PointsLedger.objects.create(
        user_id=user_id,
        points=points,
        reason_code=reason_code,
        reference_type=reference_type,
        reference_id=str(reference_id),
    )


def create_notification(user_id, ntype, title, body, link_url=""):
    return Notification.objects.create(
        user_id=user_id, type=ntype, title=title, body=body, link_url=link_url
    )


def check_and_award_badges(user_id):
    user = User.objects.get(pk=user_id)
    completed_lessons = LessonProgress.objects.filter(
        enrollment__user=user, status="completed"
    ).count()
    completed_courses = Enrollment.objects.filter(user=user, completed_at__isnull=False).count()
    external_done = ExternalLearningItem.objects.filter(user=user, status="completed").count()
    quiz_ace = QuizAttempt.objects.filter(user=user, score_percent=100).exists()

    today = date.today()
    streak = 0
    for i in range(30):
        d = today - timedelta(days=i)
        if DailyActivity.objects.filter(user=user, activity_date=d, minutes_active__gte=1).exists():
            streak += 1
        else:
            break

    checks = [
        ("first-lesson", completed_lessons >= 1),
        ("first-course", completed_courses >= 1),
        ("5-courses", completed_courses >= 5),
        ("10-courses", completed_courses >= 10),
        ("week-streak", streak >= 7),
        ("month-streak", streak >= 30),
        ("self-directed-learner", external_done >= 5),
        ("quiz-ace", quiz_ace),
    ]
    awarded = []
    for slug, ok in checks:
        if not ok:
            continue
        badge = Badge.objects.filter(slug=slug, is_active=True).first()
        if badge and not UserBadge.objects.filter(user=user, badge=badge).exists():
            UserBadge.objects.create(user=user, badge=badge)
            create_notification(user_id, "badge_earned", f"Badge earned: {badge.name}", badge.description)
            awarded.append(badge.slug)
    return awarded


def record_activity(user_id, minutes=10):
    today = date.today()
    act, _ = DailyActivity.objects.get_or_create(user_id=user_id, activity_date=today, defaults={"minutes_active": 0})
    act.minutes_active += minutes
    act.save()
    award_points(user_id, POINTS["daily_active"], "daily_active")
