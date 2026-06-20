"""
Slice B Verification — Runtime tests for all 6 applied patches.

Task 1  – LessonProgressView gating bypass fix
Task 2  – QuizSubmitView multi-select, short-answer scoring + max_attempts
Task 3  – AllowedEmailDomainPermission (DRF class) blocks disallowed domains after JWT auth
Task 4  – (Frontend – DOMPurify) Verified via code inspection only; not testable server-side
Task 5  – get_object_or_404 returns 404 on bad UUIDs (spot-checks across views)
Task 6  – ManagerAssignView assigned_count includes updated enrollments
"""

import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import Department, Role, UserRole
from apps.courses.models import Course, Lesson, Module
from apps.learning.models import (
    Enrollment, LessonProgress, Question, QuestionOption,
    Quiz, QuizAttempt,
)

User = get_user_model()

# ── Shared helpers ────────────────────────────────────────────────────────────

def make_user(email, password="Pass1234!", roles=("learner",), is_superuser=False, **kw):
    u = User.objects.create_user(email=email, password=password, full_name=kw.pop("full_name", "Test User"), **kw)
    if is_superuser:
        u.is_superuser = True
        u.is_staff = True
        u.save()
    for role_name in roles:
        role, _ = Role.objects.get_or_create(name=role_name)
        UserRole.objects.get_or_create(user=u, role=role)
    return u


def make_course(slug="test-course", published=True):
    return Course.objects.create(
        title="Test Course", slug=slug, is_published=published,
    )


def make_module(course, order=0):
    return Module.objects.create(course=course, title="Module 1", display_order=order)


def make_lesson(module, content_type="article", order=0):
    return Lesson.objects.create(
        module=module, title="Lesson", content_type=content_type, display_order=order,
    )


def make_quiz(lesson, is_gating=True, pass_threshold=70, max_attempts=None):
    return Quiz.objects.create(
        lesson=lesson, title="Quiz", is_gating=is_gating,
        pass_threshold_percent=pass_threshold, max_attempts=max_attempts,
    )


def make_question(quiz, qtype="single", points=1):
    return Question.objects.create(
        quiz=quiz, question_text="What is 1+1?", question_type=qtype, points=points,
    )


def make_option(question, text, correct=False):
    return QuestionOption.objects.create(
        question=question, option_text=text, is_correct=correct,
    )


def client_for(user):
    c = APIClient()
    c.force_authenticate(user=user)
    return c


# ═════════════════════════════════════════════════════════════════════════════
# TASK 1 — LessonProgressView: gating quiz must block {"status": "completed"}
# ═════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
class TestTask1GatingBypass:

    def _setup(self):
        learner = make_user("t1@test.local")
        course = make_course("t1-course")
        mod = make_module(course)
        # lesson_0 is a quiz lesson that gates lesson_1
        quiz_lesson = make_lesson(mod, content_type="quiz", order=0)
        article_lesson = make_lesson(mod, content_type="article", order=1)
        quiz = make_quiz(quiz_lesson, is_gating=True)
        enrollment = Enrollment.objects.create(
            user=learner, course=course, enrollment_source="self",
        )
        return learner, course, quiz_lesson, article_lesson, quiz, enrollment

    def test_progress_blocked_when_quiz_pending(self):
        """POST /lessons/{id}/progress with status=completed must return 400 when a gating quiz is not passed."""
        learner, course, quiz_lesson, article_lesson, quiz, enrollment = self._setup()
        c = client_for(learner)
        res = c.post(
            f"/api/v1/lessons/{article_lesson.id}/progress",
            {"status": "completed"},
            format="json",
        )
        assert res.status_code == status.HTTP_400_BAD_REQUEST, (
            f"Expected 400 QUIZ_REQUIRED but got {res.status_code}: {res.data}"
        )
        assert res.data.get("error", {}).get("code") == "QUIZ_REQUIRED"

    def test_progress_in_progress_allowed_when_quiz_pending(self):
        """Non-completed status updates must still be allowed even with a pending gating quiz."""
        learner, course, quiz_lesson, article_lesson, quiz, enrollment = self._setup()
        c = client_for(learner)
        res = c.post(
            f"/api/v1/lessons/{article_lesson.id}/progress",
            {"status": "in_progress", "seconds_watched": 30},
            format="json",
        )
        assert res.status_code == status.HTTP_200_OK, (
            f"in_progress update should not be gated, got {res.status_code}: {res.data}"
        )

    def test_progress_completed_allowed_after_quiz_passed(self):
        """completed is allowed once the gating quiz has a passing attempt."""
        learner, course, quiz_lesson, article_lesson, quiz, enrollment = self._setup()
        # Record a passing attempt
        QuizAttempt.objects.create(
            quiz=quiz, user=learner, score_percent=100, passed=True,
        )
        c = client_for(learner)
        res = c.post(
            f"/api/v1/lessons/{article_lesson.id}/progress",
            {"status": "completed"},
            format="json",
        )
        assert res.status_code == status.HTTP_200_OK, (
            f"Expected 200 after quiz passed, got {res.status_code}: {res.data}"
        )


# ═════════════════════════════════════════════════════════════════════════════
# TASK 2 — QuizSubmitView: multi-select, short-answer scoring + max_attempts
# ═════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
class TestTask2QuizScoring:

    def _base(self, is_gating=False, max_attempts=None):
        learner = make_user("t2@test.local")
        course = make_course("t2-course")
        mod = make_module(course)
        quiz_lesson = make_lesson(mod, content_type="quiz")
        quiz = make_quiz(quiz_lesson, is_gating=is_gating, pass_threshold=70, max_attempts=max_attempts)
        Enrollment.objects.create(user=learner, course=course, enrollment_source="self")
        return learner, quiz, quiz_lesson

    # ── Multi-select ──────────────────────────────────────────────────────────

    def test_multi_select_all_correct_scores_full(self):
        learner, quiz, _ = self._base()
        q = make_question(quiz, qtype="multi", points=2)
        o1 = make_option(q, "A", correct=True)
        o2 = make_option(q, "B", correct=True)
        o3 = make_option(q, "C", correct=False)

        attempt = QuizAttempt.objects.create(quiz=quiz, user=learner)
        c = client_for(learner)
        res = c.post(
            f"/api/v1/quiz-attempts/{attempt.id}/submit",
            {"answers": {str(q.id): [str(o1.id), str(o2.id)]}},
            format="json",
        )
        assert res.status_code == 200
        assert res.data["score_percent"] == 100, f"Expected 100, got {res.data['score_percent']}"
        assert res.data["passed"] is True

    def test_multi_select_partial_scores_zero(self):
        """Selecting only one of two required options must score 0 (all-or-nothing)."""
        learner, quiz, _ = self._base()
        q = make_question(quiz, qtype="multi", points=2)
        o1 = make_option(q, "A", correct=True)
        o2 = make_option(q, "B", correct=True)

        attempt = QuizAttempt.objects.create(quiz=quiz, user=learner)
        c = client_for(learner)
        res = c.post(
            f"/api/v1/quiz-attempts/{attempt.id}/submit",
            {"answers": {str(q.id): [str(o1.id)]}},  # missing o2
            format="json",
        )
        assert res.status_code == 200
        assert res.data["score_percent"] == 0, f"Partial multi-select should score 0, got {res.data['score_percent']}"

    def test_multi_select_extra_wrong_option_scores_zero(self):
        """Selecting correct options plus a wrong one must score 0."""
        learner, quiz, _ = self._base()
        q = make_question(quiz, qtype="multi", points=2)
        o1 = make_option(q, "A", correct=True)
        o2 = make_option(q, "B", correct=True)
        o3 = make_option(q, "C", correct=False)

        attempt = QuizAttempt.objects.create(quiz=quiz, user=learner)
        c = client_for(learner)
        res = c.post(
            f"/api/v1/quiz-attempts/{attempt.id}/submit",
            {"answers": {str(q.id): [str(o1.id), str(o2.id), str(o3.id)]}},
            format="json",
        )
        assert res.status_code == 200
        assert res.data["score_percent"] == 0, f"Extra wrong option should score 0, got {res.data['score_percent']}"

    # ── Short-answer ──────────────────────────────────────────────────────────

    def test_short_answer_exact_match_scores_full(self):
        learner, quiz, _ = self._base()
        q = make_question(quiz, qtype="short_answer", points=4)
        make_option(q, "Paris", correct=True)  # correct text stored as option

        attempt = QuizAttempt.objects.create(quiz=quiz, user=learner)
        c = client_for(learner)
        res = c.post(
            f"/api/v1/quiz-attempts/{attempt.id}/submit",
            {"answers": {str(q.id): "Paris"}},
            format="json",
        )
        assert res.status_code == 200
        assert res.data["score_percent"] == 100, f"Expected 100, got {res.data['score_percent']}"

    def test_short_answer_case_insensitive(self):
        learner, quiz, _ = self._base()
        q = make_question(quiz, qtype="short_answer", points=4)
        make_option(q, "Paris", correct=True)

        attempt = QuizAttempt.objects.create(quiz=quiz, user=learner)
        c = client_for(learner)
        res = c.post(
            f"/api/v1/quiz-attempts/{attempt.id}/submit",
            {"answers": {str(q.id): "paris"}},
            format="json",
        )
        assert res.status_code == 200
        assert res.data["score_percent"] == 100, "Short-answer should be case-insensitive"

    def test_short_answer_wrong_answer_scores_zero(self):
        learner, quiz, _ = self._base()
        q = make_question(quiz, qtype="short_answer", points=4)
        make_option(q, "Paris", correct=True)

        attempt = QuizAttempt.objects.create(quiz=quiz, user=learner)
        c = client_for(learner)
        res = c.post(
            f"/api/v1/quiz-attempts/{attempt.id}/submit",
            {"answers": {str(q.id): "London"}},
            format="json",
        )
        assert res.status_code == 200
        assert res.data["score_percent"] == 0

    # ── max_attempts ─────────────────────────────────────────────────────────

    def test_max_attempts_enforced(self):
        """After max_attempts completed submissions, further submission returns 400."""
        learner, quiz, _ = self._base(max_attempts=2)
        q = make_question(quiz, qtype="single")
        make_option(q, "Right", correct=True)

        from django.utils import timezone

        # Exhaust max_attempts with 2 already-submitted attempts
        for _ in range(2):
            QuizAttempt.objects.create(
                quiz=quiz, user=learner,
                score_percent=0, passed=False,
                submitted_at=timezone.now(),
            )

        # Now try a 3rd attempt
        new_attempt = QuizAttempt.objects.create(quiz=quiz, user=learner)
        c = client_for(learner)
        res = c.post(
            f"/api/v1/quiz-attempts/{new_attempt.id}/submit",
            {"answers": {}},
            format="json",
        )
        assert res.status_code == status.HTTP_400_BAD_REQUEST, (
            f"Expected 400 MAX_ATTEMPTS_EXCEEDED, got {res.status_code}: {res.data}"
        )
        assert res.data.get("error", {}).get("code") == "MAX_ATTEMPTS_EXCEEDED"

    def test_max_attempts_not_exceeded_allows_submit(self):
        """Submission is allowed when attempt count is under max_attempts."""
        learner, quiz, _ = self._base(max_attempts=3)
        q = make_question(quiz, qtype="single")
        o = make_option(q, "Right", correct=True)

        from django.utils import timezone
        QuizAttempt.objects.create(
            quiz=quiz, user=learner, score_percent=0, passed=False,
            submitted_at=timezone.now(),
        )

        new_attempt = QuizAttempt.objects.create(quiz=quiz, user=learner)
        c = client_for(learner)
        res = c.post(
            f"/api/v1/quiz-attempts/{new_attempt.id}/submit",
            {"answers": {str(q.id): str(o.id)}},
            format="json",
        )
        assert res.status_code == 200, f"Attempt 2 of 3 should be allowed, got {res.status_code}"

    def test_max_attempts_none_means_unlimited(self):
        """When max_attempts is None (null), there is no limit."""
        learner, quiz, _ = self._base(max_attempts=None)
        q = make_question(quiz, qtype="single")
        o = make_option(q, "Right", correct=True)

        from django.utils import timezone
        for _ in range(10):
            QuizAttempt.objects.create(
                quiz=quiz, user=learner, score_percent=0, passed=False,
                submitted_at=timezone.now(),
            )

        new_attempt = QuizAttempt.objects.create(quiz=quiz, user=learner)
        c = client_for(learner)
        res = c.post(
            f"/api/v1/quiz-attempts/{new_attempt.id}/submit",
            {"answers": {str(q.id): str(o.id)}},
            format="json",
        )
        assert res.status_code == 200, "Unlimited attempts should always allow submission"


# ═════════════════════════════════════════════════════════════════════════════
# TASK 3 — AllowedEmailDomainPermission blocks disallowed domains post-JWT
# ═════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
class TestTask3EmailDomainPermission:

    def test_disallowed_domain_blocked_on_api(self):
        """
        A user whose email domain is NOT in ALLOWED_EMAIL_DOMAINS must receive 403
        when hitting a protected API endpoint — even with a valid JWT.
        We simulate this by creating a user with a disallowed domain and using
        force_authenticate (which bypasses token validation but triggers DRF
        permission classes including AllowedEmailDomainPermission).
        """
        # Bypass email domain validation at creation time — write directly
        bad_user = User(
            email="intruder@evil.com",
            full_name="Evil User",
            is_active=True,
        )
        bad_user.set_password("Pass1234!")
        bad_user.save()

        c = client_for(bad_user)
        res = c.get("/api/v1/users/me/enrollments")
        assert res.status_code == status.HTTP_403_FORBIDDEN, (
            f"Expected 403 for disallowed domain, got {res.status_code}: {res.data}"
        )
        # The custom_exception_handler wraps the permission message; the
        # DOMAIN_NOT_ALLOWED code appears nested inside the error payload.
        response_str = str(res.data)
        assert "DOMAIN_NOT_ALLOWED" in response_str, (
            f"Expected DOMAIN_NOT_ALLOWED in response, got: {res.data}"
        )

    def test_allowed_domain_passes(self):
        """A user with an allowed domain must not be blocked."""
        good_user = make_user("good@test.local")
        c = client_for(good_user)
        res = c.get("/api/v1/users/me/enrollments")
        assert res.status_code == status.HTTP_200_OK, (
            f"Allowed domain should pass, got {res.status_code}: {res.data}"
        )

    def test_disallowed_domain_blocked_on_protected_post(self):
        """Domain check applies to POST requests too."""
        bad_user = User(email="hacker@notallowed.io", full_name="Hacker", is_active=True)
        bad_user.set_password("Pass1234!")
        bad_user.save()

        c = client_for(bad_user)
        # /api/v1/manager/assignments is the correct URL
        res = c.post("/api/v1/manager/assignments", {}, format="json")
        assert res.status_code == status.HTTP_403_FORBIDDEN, (
            f"Expected 403, got {res.status_code}: {res.data}"
        )
        response_str = str(res.data)
        assert "DOMAIN_NOT_ALLOWED" in response_str, (
            f"Expected DOMAIN_NOT_ALLOWED in response body, got: {res.data}"
        )


# ═════════════════════════════════════════════════════════════════════════════
# TASK 5 — get_object_or_404 returns 404 on bad UUIDs (spot-checks)
# ═════════════════════════════════════════════════════════════════════════════

NONEXISTENT_UUID = "00000000-0000-0000-0000-000000000001"


@pytest.mark.django_db
class TestTask5GetObjectOr404:

    def _learner(self):
        return make_user("t5@test.local")

    def test_lesson_detail_bad_id_returns_404(self):
        c = client_for(self._learner())
        res = c.get(f"/api/v1/lessons/{NONEXISTENT_UUID}/detail")
        assert res.status_code == 404, f"Expected 404, got {res.status_code}"

    def test_lesson_progress_bad_id_returns_404(self):
        c = client_for(self._learner())
        res = c.post(
            f"/api/v1/lessons/{NONEXISTENT_UUID}/progress",
            {"status": "in_progress"}, format="json",
        )
        assert res.status_code == 404, f"Expected 404, got {res.status_code}"

    def test_lesson_complete_bad_id_returns_404(self):
        c = client_for(self._learner())
        res = c.post(f"/api/v1/lessons/{NONEXISTENT_UUID}/complete", {}, format="json")
        assert res.status_code == 404, f"Expected 404, got {res.status_code}"

    def test_quiz_detail_bad_id_returns_404(self):
        c = client_for(self._learner())
        res = c.get(f"/api/v1/lessons/{NONEXISTENT_UUID}/quiz")
        assert res.status_code == 404, f"Expected 404, got {res.status_code}"

    def test_quiz_submit_bad_attempt_id_returns_404(self):
        c = client_for(self._learner())
        res = c.post(
            f"/api/v1/quiz-attempts/{NONEXISTENT_UUID}/submit",
            {"answers": {}}, format="json",
        )
        assert res.status_code == 404, f"Expected 404, got {res.status_code}"

    def test_quiz_start_bad_quiz_id_returns_404(self):
        c = client_for(self._learner())
        res = c.post(f"/api/v1/quizzes/{NONEXISTENT_UUID}/attempts/start", {}, format="json")
        assert res.status_code == 404, f"Expected 404, got {res.status_code}"

    def test_enroll_bad_course_id_returns_404(self):
        c = client_for(self._learner())
        res = c.post(f"/api/v1/courses/{NONEXISTENT_UUID}/enroll", {}, format="json")
        assert res.status_code == 404, f"Expected 404, got {res.status_code}"

    def test_course_progress_bad_course_id_returns_404(self):
        c = client_for(self._learner())
        res = c.get(f"/api/v1/courses/{NONEXISTENT_UUID}/my-progress")
        assert res.status_code == 404, f"Expected 404, got {res.status_code}"

    def test_assignment_view_bad_id_returns_404(self):
        c = client_for(self._learner())
        res = c.get(f"/api/v1/lessons/{NONEXISTENT_UUID}/assignment")
        assert res.status_code == 404, f"Expected 404, got {res.status_code}"

    def test_submission_create_bad_assignment_id_returns_404(self):
        c = client_for(self._learner())
        res = c.post(
            f"/api/v1/assignments/{NONEXISTENT_UUID}/submissions",
            {"content_text": "hello"}, format="json",
        )
        assert res.status_code == 404, f"Expected 404, got {res.status_code}"

    def test_submission_file_bad_id_returns_404(self):
        c = client_for(self._learner())
        res = c.get(f"/api/v1/submissions/{NONEXISTENT_UUID}/file")
        assert res.status_code == 404, f"Expected 404, got {res.status_code}"

    def test_grade_submission_bad_id_returns_404(self):
        admin = make_user("t5admin@test.local", roles=("admin",), is_superuser=True)
        c = client_for(admin)
        res = c.post(
            f"/api/v1/submissions/{NONEXISTENT_UUID}/grade",
            {"score": 80}, format="json",
        )
        assert res.status_code == 404, f"Expected 404, got {res.status_code}"


# ═════════════════════════════════════════════════════════════════════════════
# TASK 6 — ManagerAssignView: assigned_count includes updated (re-assigned) enrollments
# ═════════════════════════════════════════════════════════════════════════════

@pytest.mark.django_db
class TestTask6AssignedCount:

    def _setup(self):
        mgr = make_user("t6mgr@test.local", roles=("manager",))
        learner = make_user("t6learner@test.local")
        learner.manager = mgr
        learner.save()
        course = make_course("t6-course", published=True)
        return mgr, learner, course

    def test_new_assignment_counted(self):
        """Fresh assignment must appear in assigned_count."""
        mgr, learner, course = self._setup()
        c = client_for(mgr)
        res = c.post(
            "/api/v1/manager/assignments",
            {"course_id": str(course.id), "user_ids": [str(learner.id)], "due_date": "2027-01-01"},
            format="json",
        )
        assert res.status_code == 200
        assert res.data["assigned_count"] == 1, (
            f"New assignment should count as 1, got {res.data['assigned_count']}"
        )

    def test_reassignment_with_due_date_counted(self):
        """
        Re-assigning a course to already-enrolled user with a new due_date
        must show assigned_count >= 1 (the bug was it showed 0).
        """
        mgr, learner, course = self._setup()
        # Pre-enroll the learner
        Enrollment.objects.create(
            user=learner, course=course, enrollment_source="assigned",
        )
        c = client_for(mgr)
        res = c.post(
            "/api/v1/manager/assignments",
            {
                "course_id": str(course.id),
                "user_ids": [str(learner.id)],
                "due_date": "2027-06-30",  # updating due date
            },
            format="json",
        )
        assert res.status_code == 200
        assert res.data["assigned_count"] >= 1, (
            f"Re-assign with due_date should increment assigned_count, "
            f"got {res.data['assigned_count']} — this is the Task 6 bug"
        )

    def test_reassignment_without_due_date_not_counted(self):
        """
        Re-assigning without a due_date is a no-op update; user goes to skipped,
        not updated, so assigned_count stays 0.
        """
        mgr, learner, course = self._setup()
        Enrollment.objects.create(user=learner, course=course, enrollment_source="assigned")
        c = client_for(mgr)
        res = c.post(
            "/api/v1/manager/assignments",
            {"course_id": str(course.id), "user_ids": [str(learner.id)]},  # no due_date
            format="json",
        )
        assert res.status_code == 200
        assert res.data["assigned_count"] == 0, (
            "Re-assign without due_date is a no-op and should count 0"
        )

    def test_mixed_new_and_updated_counted_together(self):
        """assigned_count = new enrollments + updated (due_date changed) enrollments."""
        mgr = make_user("t6mgr2@test.local", roles=("manager",))
        learner_new = make_user("t6new@test.local")
        learner_existing = make_user("t6exist@test.local")
        for u in (learner_new, learner_existing):
            u.manager = mgr
            u.save()
        course = make_course("t6-mixed-course", published=True)
        # Pre-enroll only learner_existing
        Enrollment.objects.create(
            user=learner_existing, course=course, enrollment_source="assigned",
        )
        c = client_for(mgr)
        res = c.post(
            "/api/v1/manager/assignments",
            {
                "course_id": str(course.id),
                "user_ids": [str(learner_new.id), str(learner_existing.id)],
                "due_date": "2027-12-31",
            },
            format="json",
        )
        assert res.status_code == 200
        assert res.data["assigned_count"] == 2, (
            f"1 new + 1 updated should give assigned_count=2, got {res.data['assigned_count']}"
        )
