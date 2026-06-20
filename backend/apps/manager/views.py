from django.contrib.auth import get_user_model
from django.db.models import Avg
from rest_framework.permissions import IsAuthenticated
from apps.accounts.permissions import AllowedEmailDomainPermission
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.courses.models import Course
from apps.learning.models import Enrollment
from apps.gamification.services import create_notification

User = get_user_model()


def _team_user_ids(manager_id):
    """Direct reports plus one level of indirect reports."""
    ids = list(User.objects.filter(manager_id=manager_id, is_active=True).values_list("id", flat=True))
    for uid in list(ids):
        ids.extend(User.objects.filter(manager_id=uid, is_active=True).values_list("id", flat=True))
    return ids


def _team_queryset(user):
    if user.has_role("admin"):
        return User.objects.filter(is_active=True, deleted_at__isnull=True).select_related("department")
    team_ids = _team_user_ids(user.id)
    return User.objects.filter(id__in=team_ids, is_active=True).select_related("department")


class TeamView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        if not request.user.has_role("manager", "admin"):
            return Response(status=403)
        members = []
        for u in _team_queryset(request.user).order_by("full_name"):
            enrollments = Enrollment.objects.filter(user=u).select_related("course")
            avg_prog = enrollments.aggregate(a=Avg("progress_percent"))["a"] or 0
            latest_completion = (
                enrollments.filter(completed_at__isnull=False)
                .order_by("-completed_at")
                .values_list("completed_at", flat=True)
                .first()
            )
            members.append({
                "id": str(u.id),
                "full_name": u.full_name,
                "email": u.email,
                "avatar_url": u.avatar_url,
                "progress_percent": round(avg_prog),
                "department": u.department.name if u.department else None,
                "last_completed_at": latest_completion,
            })
        return Response(members)


class TeamOverviewView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        if not request.user.has_role("manager", "admin"):
            return Response(status=403)
        if request.user.has_role("admin"):
            team_ids = list(
                User.objects.filter(is_active=True, deleted_at__isnull=True).values_list("id", flat=True)
            )
        else:
            team_ids = _team_user_ids(request.user.id)
        enrollments = Enrollment.objects.filter(user_id__in=team_ids)
        return Response({
            "team_size": len(team_ids),
            "avg_completion": round(enrollments.aggregate(a=Avg("progress_percent"))["a"] or 0),
            "total_enrollments": enrollments.count(),
        })


class TeamCompletionsView(APIView):
    """Audit list of course completions with exact timestamps."""

    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        if not request.user.has_role("manager", "admin"):
            return Response(status=403)
        qs = _team_queryset(request.user)
        team_ids = list(qs.values_list("id", flat=True))
        rows = (
            Enrollment.objects.filter(user_id__in=team_ids, completed_at__isnull=False)
            .select_related("user", "course")
            .order_by("-completed_at")[:100]
        )
        return Response([
            {
                "user_id": str(e.user_id),
                "user_name": e.user.full_name,
                "user_email": e.user.email,
                "course_id": str(e.course_id),
                "course_title": e.course.title,
                "completed_at": e.completed_at,
                "progress_percent": e.progress_percent,
            }
            for e in rows
        ])


class ManagerAssignView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def post(self, request):
        if not request.user.has_role("manager", "admin"):
            return Response(status=403)
        course_id = request.data.get("course_id")
        user_ids = request.data.get("user_ids") or []
        if not course_id or not user_ids:
            return Response(
                {"error": {"message": "course_id and user_ids are required."}},
                status=400,
            )
        if not Course.objects.filter(pk=course_id, is_published=True).exists():
            return Response({"error": {"message": "Course not found."}}, status=404)
        due = request.data.get("due_date")
        allowed_ids = set(str(x) for x in _team_queryset(request.user).values_list("id", flat=True))
        created = []
        updated = []
        skipped = []
        for uid in user_ids:
            if str(uid) not in allowed_ids and not request.user.has_role("admin"):
                skipped.append(str(uid))
                continue
            e, c = Enrollment.objects.get_or_create(
                user_id=uid,
                course_id=course_id,
                defaults={"enrolled_by": request.user, "enrollment_source": "assigned", "due_date": due},
            )
            if c:
                create_notification(
                    str(uid),
                    "course_assigned",
                    "Course assigned",
                    "Your manager assigned a new course",
                )
                created.append(str(e.id))
            else:
                if due:
                    e.due_date = due
                    e.enrollment_source = "assigned"
                    e.save(update_fields=["due_date", "enrollment_source"])
                    updated.append(str(uid))
                else:
                    skipped.append(str(uid))
        return Response({"created": created, "skipped": skipped, "assigned_count": len(created) + len(updated)})


class ManagerNudgeView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def post(self, request):
        if not request.user.has_role("manager", "admin"):
            return Response(status=403)
        user_id = request.data["user_id"]
        create_notification(
            user_id,
            "nudge_from_manager",
            "Learning nudge",
            request.data.get("message", "Please continue your learning."),
        )
        return Response({"sent": True})


class CourseProgressHeatmapView(APIView):
    """Rows = team members, columns = published courses, cells = progress %."""

    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        if not request.user.has_role("manager", "admin"):
            return Response(status=403)
        users = list(_team_queryset(request.user).order_by("full_name")[:50])
        courses = list(Course.objects.filter(is_published=True).order_by("title"))
        user_ids = [u.id for u in users]
        enrollments = Enrollment.objects.filter(user_id__in=user_ids, course__in=courses)
        progress_map = {(str(e.user_id), str(e.course_id)): e.progress_percent for e in enrollments}
        matrix = []
        for u in users:
            row = [progress_map.get((str(u.id), str(c.id)), 0) for c in courses]
            matrix.append(row)
        return Response({
            "users": [{"id": str(u.id), "name": u.full_name, "email": u.email} for u in users],
            "courses": [{"id": str(c.id), "title": c.title, "slug": c.slug} for c in courses],
            "matrix": matrix,
        })


class SkillGapHeatmapView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        if not request.user.has_role("manager", "admin"):
            return Response(status=403)
        from apps.skills.models import Skill, UserSkill

        team_ids = list(_team_queryset(request.user).values_list("id", flat=True)[:50])
        users = User.objects.filter(id__in=team_ids).order_by("full_name")[:10]
        skills = Skill.objects.filter(is_active=True)[:8]
        matrix = []
        for u in users:
            row = []
            for sk in skills:
                us = UserSkill.objects.filter(user=u, skill=sk).first()
                row.append(us.self_rated_level if us else 0)
            matrix.append(row)
        return Response({
            "users": [{"id": str(u.id), "name": u.full_name} for u in users],
            "skills": [s.name for s in skills],
            "matrix": matrix,
        })
