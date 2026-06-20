import secrets
from pathlib import Path

from django.conf import settings
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdmin, AllowedEmailDomainPermission
from apps.courses.models import Course, Lesson, LessonContentArticle, LessonContentVideo
from apps.learning.models import (
    Assignment, Enrollment, LessonProgress, Question, QuestionOption,
    Quiz, QuizAttempt, Submission,
)
from apps.learning.services.progress_service import recalculate_course_progress
from apps.learning.services.quiz_gate_service import can_mark_lesson_complete, pending_gating_quizzes_before_lesson
from apps.gamification.services import award_points, check_and_award_badges, create_notification, record_activity


class LessonDetailView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request, lesson_id):
        lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=lesson_id)
        course = lesson.module.course
        data = {
            "id": str(lesson.id),
            "title": lesson.title,
            "content_type": lesson.content_type,
            "duration_minutes": lesson.duration_minutes,
            "course": {"id": str(course.id), "slug": course.slug, "title": course.title},
            "module_title": lesson.module.title,
        }
        if lesson.content_type == "video":
            try:
                v = lesson.video
                data["video"] = {
                    "provider": v.provider,
                    "embed_url": v.embed_url,
                    "thumbnail_url": v.thumbnail_url,
                    "supports_progress_tracking": v.supports_progress_tracking,
                    "duration_seconds": v.duration_seconds or lesson.duration_minutes * 60,
                }
            except LessonContentVideo.DoesNotExist:
                data["video"] = None
        elif lesson.content_type == "article":
            try:
                data["article"] = {"body_markdown": lesson.article.body_markdown}
            except LessonContentArticle.DoesNotExist:
                data["article"] = {"body_markdown": ""}
        elif lesson.content_type == "quiz":
            try:
                data["quiz_id"] = str(lesson.quiz.lesson_id)
            except Quiz.DoesNotExist:
                data["quiz_id"] = None
        elif lesson.content_type == "assignment":
            try:
                data["assignment_id"] = str(lesson.assignment.lesson_id)
            except Assignment.DoesNotExist:
                data["assignment_id"] = None

        enrollment = None
        try:
            enrollment = Enrollment.objects.get(user=request.user, course=course)
            lp = LessonProgress.objects.filter(enrollment=enrollment, lesson=lesson).first()
            can_complete, gate_message = can_mark_lesson_complete(enrollment, lesson)
            data["progress"] = {
                "status": lp.status if lp else "not_started",
                "progress_percent": enrollment.progress_percent,
                "can_mark_complete": can_complete,
                "gate_message": gate_message,
            }
            data["pending_gating_quizzes"] = pending_gating_quizzes_before_lesson(enrollment, lesson)
        except Enrollment.DoesNotExist:
            if not lesson.is_preview:
                return Response({"error": {"message": "Not enrolled"}}, status=403)
            data["progress"] = {
                "status": "not_started",
                "progress_percent": 0,
                "can_mark_complete": False,
                "gate_message": None,
            }
            data["pending_gating_quizzes"] = []

        all_lessons = []
        for m in course.modules.prefetch_related("lessons").all():
            for l in m.lessons.all():
                status_val = "not_started"
                if enrollment := Enrollment.objects.filter(user=request.user, course=course).first():
                    lp2 = LessonProgress.objects.filter(enrollment=enrollment, lesson=l).first()
                    if lp2:
                        status_val = lp2.status
                all_lessons.append({
                    "id": str(l.id),
                    "title": l.title,
                    "module_title": m.title,
                    "status": status_val,
                    "content_type": l.content_type,
                })
        data["sidebar"] = all_lessons
        return Response(data)


class EnrollView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def post(self, request, course_id):
        course = get_object_or_404(Course, pk=course_id)
        enrollment, created = Enrollment.objects.get_or_create(
            user=request.user, course=course,
            defaults={"enrollment_source": "self"},
        )
        if not created:
            return Response({"detail": "Already enrolled"}, status=400)
        return Response({"id": str(enrollment.id), "progress_percent": 0}, status=201)


class MyEnrollmentsView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        enrollments = Enrollment.objects.filter(user=request.user).select_related("course")
        return Response([
            {
                "id": str(e.id),
                "course": {"id": str(e.course_id), "title": e.course.title, "slug": e.course.slug, "cover_image_url": e.course.cover_image_url},
                "progress_percent": e.progress_percent,
                "completed_at": e.completed_at,
                "last_accessed_at": e.last_accessed_at,
            }
            for e in enrollments
        ])


class LessonProgressView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def post(self, request, lesson_id):
        lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=lesson_id)
        enrollment = get_object_or_404(Enrollment, user=request.user, course=lesson.module.course)
        data = request.data
        # Task 1: Enforce gating quiz before allowing completion via this endpoint
        if data.get("status") == "completed":
            can_complete, gate_message = can_mark_lesson_complete(enrollment, lesson)
            if not can_complete:
                return Response(
                    {"error": {"code": "QUIZ_REQUIRED", "message": gate_message or "Complete the required quiz first.", "details": {}}},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        lp, _ = LessonProgress.objects.update_or_create(
            enrollment=enrollment, lesson=lesson,
            defaults={
                "status": data.get("status", "in_progress"),
                "seconds_watched": data.get("seconds_watched", 0),
                "last_position_seconds": data.get("last_position_seconds", 0),
                "completion_method": data.get("completion_method"),
            },
        )
        if data.get("status") == "completed":
            lp.completed_at = timezone.now()
            lp.save()
            award_points(str(request.user.id), 10, "lesson_complete", "lesson", lesson_id)
            check_and_award_badges(str(request.user.id))
        record_activity(str(request.user.id))
        recalculate_course_progress(enrollment.id)
        enrollment.refresh_from_db()
        return Response({"progress_percent": enrollment.progress_percent, "status": lp.status})


class CompleteLessonView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def post(self, request, lesson_id):
        lesson = get_object_or_404(Lesson.objects.select_related("module__course"), pk=lesson_id)
        enrollment = get_object_or_404(Enrollment, user=request.user, course=lesson.module.course)
        can_complete, gate_message = can_mark_lesson_complete(enrollment, lesson)
        if not can_complete:
            return Response(
                {"error": {"code": "QUIZ_REQUIRED", "message": gate_message or "Complete the required quiz first.", "details": {}}},
                status=status.HTTP_400_BAD_REQUEST,
            )
        lp, _ = LessonProgress.objects.update_or_create(
            enrollment=enrollment, lesson=lesson,
            defaults={
                "status": "completed",
                "completed_at": timezone.now(),
                "completion_method": request.data.get("completion_method", "manual"),
            },
        )
        award_points(str(request.user.id), 10, "lesson_complete", "lesson", lesson_id)
        check_and_award_badges(str(request.user.id))
        record_activity(str(request.user.id))
        recalculate_course_progress(enrollment.id)
        enrollment.refresh_from_db()
        return Response({"progress_percent": enrollment.progress_percent, "status": "completed"})


class CourseProgressView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request, course_id):
        enrollment = get_object_or_404(Enrollment, user=request.user, course_id=course_id)
        progress = {str(lp.lesson_id): lp.status for lp in LessonProgress.objects.filter(enrollment=enrollment)}
        return Response({"enrollment_id": str(enrollment.id), "progress_percent": enrollment.progress_percent, "lessons": progress})


class QuizDetailView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request, lesson_id):
        quiz = get_object_or_404(Quiz.objects.prefetch_related("questions__options"), lesson_id=lesson_id)
        questions = []
        for q in quiz.questions.all():
            questions.append({
                "id": str(q.id),
                "question_text": q.question_text,
                "question_type": q.question_type,
                "points": q.points,
                "options": [{"id": str(o.id), "option_text": o.option_text} for o in q.options.all()],
            })
        return Response({
            "id": str(quiz.lesson_id),
            "title": quiz.title,
            "pass_threshold_percent": quiz.pass_threshold_percent,
            "questions": questions,
        })


class QuizSubmitView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def post(self, request, attempt_id):
        attempt = get_object_or_404(QuizAttempt.objects.select_related("quiz"), pk=attempt_id, user=request.user)
        quiz = attempt.quiz

        # Task 2: Enforce max_attempts before accepting submission
        if quiz.max_attempts is not None:
            prior_count = QuizAttempt.objects.filter(
                quiz=quiz, user=request.user, submitted_at__isnull=False
            ).exclude(pk=attempt.pk).count()
            if prior_count >= quiz.max_attempts:
                return Response(
                    {"error": {"code": "MAX_ATTEMPTS_EXCEEDED", "message": f"Maximum of {quiz.max_attempts} attempt(s) allowed.", "details": {}}},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        answers = request.data.get("answers", {})
        total_pts = correct_pts = 0
        for q in quiz.questions.prefetch_related("options").all():
            total_pts += q.points
            q_id = str(q.id)
            if q.question_type == "single":
                # Submitted answer is a single option ID string
                correct_ids = {str(o.id) for o in q.options.filter(is_correct=True)}
                submitted = str(answers.get(q_id, ""))
                if correct_ids == {submitted}:
                    correct_pts += q.points
            elif q.question_type == "multi":
                # Submitted answer is a list of option ID strings; ALL correct options must be selected, no extras
                correct_ids = {str(o.id) for o in q.options.filter(is_correct=True)}
                submitted_ids = {str(v) for v in (answers.get(q_id) or [])}
                if submitted_ids == correct_ids:
                    correct_pts += q.points
            elif q.question_type == "short_answer":
                # Submitted answer is a plain string; exact case-insensitive match against any correct option text
                submitted_text = str(answers.get(q_id, "")).strip().lower()
                correct_texts = {o.option_text.strip().lower() for o in q.options.filter(is_correct=True)}
                if submitted_text and submitted_text in correct_texts:
                    correct_pts += q.points

        score = round(100 * correct_pts / total_pts) if total_pts else 0
        passed = score >= quiz.pass_threshold_percent
        attempt.score_percent = score
        attempt.passed = passed
        attempt.submitted_at = timezone.now()
        attempt.answers_json = answers
        attempt.save()
        if passed and quiz.is_gating:
            lesson = quiz.lesson
            enrollment = get_object_or_404(Enrollment, user=request.user, course=lesson.module.course)
            LessonProgress.objects.update_or_create(
                enrollment=enrollment, lesson=lesson,
                defaults={"status": "completed", "completed_at": timezone.now(), "completion_method": "quiz"},
            )
            recalculate_course_progress(enrollment.id)
        if score == 100:
            check_and_award_badges(str(request.user.id))
        return Response({"score_percent": score, "passed": passed})


class QuizStartView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def post(self, request, quiz_id):
        quiz = get_object_or_404(Quiz, pk=quiz_id)
        attempt = QuizAttempt.objects.create(quiz=quiz, user=request.user)
        return Response({"attempt_id": str(attempt.id)}, status=201)


class AssignmentView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request, lesson_id):
        a = get_object_or_404(Assignment, lesson_id=lesson_id)
        return Response({
            "id": str(a.lesson_id),
            "title": a.title,
            "instructions_markdown": a.instructions_markdown,
            "submission_type": a.submission_type,
        })


class SubmissionCreateView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def post(self, request, assignment_id):
        assignment = get_object_or_404(Assignment.objects.select_related("lesson__module__course"), pk=assignment_id)
        sub = Submission(assignment=assignment, user=request.user)
        if assignment.submission_type == "text":
            sub.content_text = request.data.get("content_text", "")
        elif assignment.submission_type == "url":
            sub.url = request.data.get("url", "")
        else:
            f = request.FILES.get("file")
            if f:
                sub.display_filename = f.name
        sub.save()
        if assignment.submission_type == "file" and request.FILES.get("file"):
            f = request.FILES["file"]
            safe = f"{sub.id}_{secrets.token_hex(8)}_{f.name.replace(' ', '_')[:60]}"
            dest = settings.STORAGE_PATH / "submissions" / str(request.user.id)
            dest.mkdir(parents=True, exist_ok=True)
            path = dest / safe
            with open(path, "wb") as out:
                for chunk in f.chunks():
                    out.write(chunk)
            sub.file_url = f"/api/v1/submissions/{sub.id}/file"
            sub.save(update_fields=["file_url"])
        instructor = assignment.lesson.module.course.instructor
        if instructor:
            create_notification(str(instructor.id), "submission_received", "New submission", f"{request.user.full_name} submitted work")
        return Response({"id": str(sub.id)}, status=201)


class SubmissionFileView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request, pk):
        sub = get_object_or_404(Submission.objects.select_related("assignment__lesson__module__course", "user"), pk=pk)
        user = request.user
        course = sub.assignment.lesson.module.course
        allowed = (
            sub.user_id == user.id
            or user.has_role("admin")
            or course.instructor_id == user.id
            or sub.user.manager_id == user.id
        )
        if not allowed:
            return Response(status=403)
        # locate file
        dest = settings.STORAGE_PATH / "submissions" / str(sub.user_id)
        if not dest.exists():
            return Response(status=404)
        for p in dest.glob(f"{sub.id}_*"):
            return FileResponse(open(p, "rb"), as_attachment=True, filename=sub.display_filename or p.name)
        files = list(dest.glob("*"))
        if files:
            return FileResponse(open(files[0], "rb"), as_attachment=True, filename=sub.display_filename or files[0].name)
        return Response(status=404)


class InstructorSubmissionsView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        if not request.user.has_role("instructor", "admin"):
            return Response(status=403)
        qs = Submission.objects.filter(status="submitted").select_related(
            "user", "assignment__lesson__module__course"
        )
        if request.user.has_role("instructor") and not request.user.has_role("admin"):
            qs = qs.filter(assignment__lesson__module__course__instructor=request.user)
        return Response([
            {
                "id": str(s.id),
                "learner": s.user.full_name,
                "course": s.assignment.lesson.module.course.title,
                "assignment": s.assignment.title,
                "submitted_at": s.submitted_at,
                "content_text": s.content_text or "",
                "url": s.url or "",
                "file_url": s.file_url or "",
            }
            for s in qs[:50]
        ])


class GradeSubmissionView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def post(self, request, pk):
        if not request.user.has_role("instructor", "admin"):
            return Response(status=403)
        sub = get_object_or_404(Submission.objects.select_related("user", "assignment"), pk=pk)
        sub.score = int(request.data.get("score", 0))
        sub.feedback_markdown = request.data.get("feedback_markdown", "")
        sub.status = "graded"
        sub.graded_by = request.user
        sub.graded_at = timezone.now()
        sub.save()
        create_notification(
            str(sub.user_id),
            "submission_graded",
            "Assignment graded",
            f"Your submission was graded: {sub.score} points",
        )
        return Response({"id": str(sub.id), "score": sub.score, "status": sub.status})
