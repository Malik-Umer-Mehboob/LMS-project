from datetime import date, timedelta

from django.conf import settings
from django.http import FileResponse
from django.utils import timezone
from rest_framework.permissions import IsAuthenticated
from apps.accounts.permissions import AllowedEmailDomainPermission
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.external.models import ExternalCertification, ExternalLearningItem, ExternalLearningSkill
from apps.skills.models import UserSkill
from apps.skills.services.skill_gap_service import compute_gap, gap_to_dict
from apps.learning.models import Enrollment


class ExternalLearningListView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        qs = ExternalLearningItem.objects.filter(user=request.user)
        if request.query_params.get("status"):
            qs = qs.filter(status=request.query_params["status"])
        return Response([{
            "id": str(i.id), "title": i.title, "provider": i.provider, "item_type": i.item_type,
            "status": i.status, "completed_on": i.completed_on, "hours_spent": str(i.hours_spent) if i.hours_spent else None,
        } for i in qs])

    def post(self, request):
        item = ExternalLearningItem.objects.create(user=request.user, **{
            k: request.data[k] for k in ("title", "provider", "item_type", "status", "notes_markdown")
            if k in request.data
        })
        return Response({"id": str(item.id)}, status=201)


class ExternalLearningSkillsView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def post(self, request, item_id):
        item = ExternalLearningItem.objects.get(pk=item_id, user=request.user)
        skill_id = request.data["skill_id"]
        level = int(request.data["level_gained"])
        ExternalLearningSkill.objects.update_or_create(item=item, skill_id=skill_id, defaults={"level_gained": level})
        us, _ = UserSkill.objects.get_or_create(user=request.user, skill_id=skill_id, defaults={"self_rated_level": level})
        old = us.self_rated_level
        if level > us.self_rated_level:
            us.self_rated_level = level
            us.save()
        gaps = [gap_to_dict(g) for g in compute_gap(request.user.id)]
        return Response({"old_level": old, "new_level": us.self_rated_level, "gaps": gaps[:5]})


class ExternalCertListView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        certs = ExternalCertification.objects.filter(user=request.user)
        today = date.today()
        result = []
        for c in certs:
            status_color = "green"
            if c.expires_on and c.expires_on < today:
                status_color = "red"
            elif c.expires_on and c.expires_on <= today + timedelta(days=30):
                status_color = "yellow"
            result.append({
                "id": str(c.id), "name": c.name, "issuer": c.issuer,
                "issued_on": c.issued_on, "expires_on": c.expires_on,
                "credential_url": c.credential_url, "proof_file_url": c.proof_file_url,
                "status_color": status_color,
            })
        return Response(result)

    def post(self, request):
        c = ExternalCertification.objects.create(user=request.user, **{
            k: request.data[k] for k in ("name", "issuer", "issued_on", "expires_on", "credential_id", "credential_url")
            if k in request.data
        })
        return Response({"id": str(c.id)}, status=201)


class LearningTimelineView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request, user_id):
        if str(request.user.id) != str(user_id) and not request.user.has_role("admin", "manager"):
            return Response(status=403)
        items = []
        for e in Enrollment.objects.filter(user_id=user_id).select_related("course"):
            items.append({
                "type": "platform", "title": e.course.title,
                "date": e.enrolled_at.isoformat(), "status": "completed" if e.completed_at else "in_progress",
            })
        for ex in ExternalLearningItem.objects.filter(user_id=user_id):
            items.append({
                "type": "external", "title": ex.title,
                "date": (ex.completed_on or ex.created_at.date()).isoformat() if ex.completed_on else ex.created_at.isoformat(),
                "status": ex.status,
            })
        items.sort(key=lambda x: x["date"], reverse=True)
        return Response(items)
