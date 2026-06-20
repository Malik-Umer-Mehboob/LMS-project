from django.contrib.auth import get_user_model
from django.db.models import Sum
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdmin, AllowedEmailDomainPermission
from apps.gamification.models import AutoAssignmentRule, Badge, Notification, PointsLedger, UserBadge

User = get_user_model()


class LeaderboardView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        qs = PointsLedger.objects.values("user_id").annotate(total=Sum("points")).order_by("-total")[:20]
        users = {str(u.id): u for u in User.objects.filter(id__in=[r["user_id"] for r in qs], leaderboard_opt_out=False)}
        results = []
        for i, row in enumerate(qs, 1):
            u = users.get(str(row["user_id"]))
            if u:
                results.append({"rank": i, "name": u.full_name, "avatar_url": u.avatar_url, "points": row["total"]})
        my_total = PointsLedger.objects.filter(user=request.user).aggregate(t=Sum("points"))["t"] or 0
        return Response({"leaderboard": results, "my_points": my_total})


class NotificationsView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        unread = Notification.objects.filter(user=request.user, is_read=False).count()
        recent = Notification.objects.filter(user=request.user)[:10]
        return Response({
            "unread_count": unread,
            "notifications": [
                {"id": str(n.id), "title": n.title, "body": n.body, "is_read": n.is_read, "link_url": n.link_url}
                for n in recent
            ],
        })

    def post(self, request):
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return Response({"unread_count": 0})


class MyGamificationView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        badges = UserBadge.objects.filter(user=request.user).select_related("badge")
        points = PointsLedger.objects.filter(user=request.user).aggregate(t=Sum("points"))["t"] or 0
        history = PointsLedger.objects.filter(user=request.user)[:10]
        return Response({
            "total_points": points,
            "badges": [{"name": b.badge.name, "icon_url": b.badge.icon_url, "awarded_at": b.awarded_at} for b in badges],
            "recent_points": [{"points": h.points, "reason": h.reason_code, "at": h.created_at} for h in history],
        })


class AutoAssignmentRulesView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        if not IsAdmin().has_permission(request, self):
            return Response(status=403)
        rules = AutoAssignmentRule.objects.select_related("course")
        return Response([{
            "id": str(r.id), "name": r.name, "condition_json": r.condition_json,
            "course_title": r.course.title, "due_days": r.due_days_from_assign, "is_active": r.is_active,
        } for r in rules])

    def post(self, request):
        if not IsAdmin().has_permission(request, self):
            return Response(status=403)
        r = AutoAssignmentRule.objects.create(
            name=request.data["name"],
            condition_json=request.data.get("condition_json", {}),
            course_id=request.data["course_id"],
            due_days_from_assign=request.data.get("due_days_from_assign", 14),
        )
        return Response({"id": str(r.id)}, status=201)
