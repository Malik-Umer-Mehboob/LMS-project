from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdmin
from apps.skills.models import JobRole, RoleSkillRequirement, Skill, SkillCategory, UserSkill
from apps.skills.serializers import (
    JobRoleSerializer,
    RoleSkillRequirementSerializer,
    SkillCategorySerializer,
    SkillSerializer,
    UserSkillSerializer,
)
from apps.skills.services.skill_gap_service import compute_gap, gap_to_dict

User = get_user_model()


class SkillListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = Skill.objects.filter(is_active=True).select_related("category")
        cat = request.query_params.get("category")
        search = request.query_params.get("search")
        if cat:
            qs = qs.filter(category__slug=cat)
        if search:
            qs = qs.filter(name__icontains=search)
        return Response(SkillSerializer(qs, many=True).data)

    def post(self, request):
        if not IsAdmin().has_permission(request, self):
            return Response(status=status.HTTP_403_FORBIDDEN)
        ser = SkillSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data, status=status.HTTP_201_CREATED)


class SkillDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        skill = Skill.objects.select_related("category").get(pk=pk)
        return Response(SkillSerializer(skill).data)

    def patch(self, request, pk):
        if not IsAdmin().has_permission(request, self):
            return Response(status=status.HTTP_403_FORBIDDEN)
        skill = Skill.objects.get(pk=pk)
        ser = SkillSerializer(skill, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data)

    def delete(self, request, pk):
        if not IsAdmin().has_permission(request, self):
            return Response(status=status.HTTP_403_FORBIDDEN)
        Skill.objects.filter(pk=pk).update(is_active=False)
        return Response(status=status.HTTP_204_NO_CONTENT)


class SkillCategoryListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(SkillCategorySerializer(SkillCategory.objects.all(), many=True).data)

    def post(self, request):
        if not IsAdmin().has_permission(request, self):
            return Response(status=status.HTTP_403_FORBIDDEN)
        ser = SkillCategorySerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data, status=status.HTTP_201_CREATED)


class JobRoleListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(JobRoleSerializer(JobRole.objects.all(), many=True).data)

    def post(self, request):
        if not IsAdmin().has_permission(request, self):
            return Response(status=status.HTTP_403_FORBIDDEN)
        ser = JobRoleSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data, status=status.HTTP_201_CREATED)


class JobRoleRequirementsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        reqs = RoleSkillRequirement.objects.filter(job_role_id=pk).select_related("skill", "skill__category")
        return Response(RoleSkillRequirementSerializer(reqs, many=True).data)

    def post(self, request, pk):
        if not IsAdmin().has_permission(request, self):
            return Response(status=status.HTTP_403_FORBIDDEN)
        items = request.data if isinstance(request.data, list) else request.data.get("requirements", [])
        for item in items:
            skill_id = item.get("skill_id")
            RoleSkillRequirement.objects.update_or_create(
                job_role_id=pk,
                skill_id=skill_id,
                defaults={"required_level": item["required_level"], "weight": item.get("weight", 1.0)},
            )
        reqs = RoleSkillRequirement.objects.filter(job_role_id=pk).select_related("skill", "skill__category")
        return Response(RoleSkillRequirementSerializer(reqs, many=True).data)


class MySkillsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        qs = UserSkill.objects.filter(user=request.user).select_related("skill", "skill__category")
        return Response(UserSkillSerializer(qs, many=True).data)


class MySkillRateView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, skill_id):
        level = int(request.data.get("self_rated_level", request.data.get("level", 3)))
        level = max(1, min(5, level))
        us, _ = UserSkill.objects.update_or_create(
            user=request.user,
            skill_id=skill_id,
            defaults={"self_rated_level": level},
        )
        return Response(UserSkillSerializer(us).data)


class SkillGapView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, user_id):
        target = User.objects.get(pk=user_id)
        if str(target.id) != str(request.user.id):
            if not (
                request.user.has_role("admin", "manager", "instructor")
                or target.manager_id == request.user.id
            ):
                return Response(status=status.HTTP_403_FORBIDDEN)
        job_role_id = request.query_params.get("job_role_id") or target.job_role_id
        gaps = compute_gap(user_id, job_role_id)
        job_role = JobRole.objects.filter(pk=job_role_id).first() if job_role_id else None
        return Response({
            "job_role": JobRoleSerializer(job_role).data if job_role else None,
            "gaps": [gap_to_dict(g) for g in gaps],
        })


class VerifySkillView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, user_id, skill_id):
        if not request.user.has_role("admin", "manager", "instructor"):
            return Response(status=status.HTTP_403_FORBIDDEN)
        level = int(request.data.get("verified_level", 3))
        us, _ = UserSkill.objects.get_or_create(
            user_id=user_id, skill_id=skill_id, defaults={"self_rated_level": level}
        )
        us.verified_level = max(1, min(5, level))
        us.verified_by = request.user
        us.verified_at = timezone.now()
        us.save()
        return Response(UserSkillSerializer(us).data)
