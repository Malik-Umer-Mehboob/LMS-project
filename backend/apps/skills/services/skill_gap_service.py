"""Pure skill-gap computation — used by API and manager views."""
from dataclasses import dataclass

from django.contrib.auth import get_user_model

from apps.skills.models import RoleSkillRequirement, UserSkill

User = get_user_model()


@dataclass
class GapItem:
    skill_id: str
    skill_name: str
    skill_slug: str
    category: str
    required_level: int
    current_level: int
    gap: int


def compute_gap(user_id, job_role_id=None) -> list[GapItem]:
    user = User.objects.get(pk=user_id)
    role_id = job_role_id or user.job_role_id
    if not role_id:
        return []

    requirements = RoleSkillRequirement.objects.filter(job_role_id=role_id).select_related(
        "skill", "skill__category"
    )
    user_skills = {
        us.skill_id: us
        for us in UserSkill.objects.filter(user_id=user_id)
    }

    gaps = []
    for req in requirements:
        us = user_skills.get(req.skill_id)
        if us and us.verified_level is not None:
            current = us.verified_level
        elif us:
            current = us.self_rated_level
        else:
            current = 0
        gap = max(0, req.required_level - current)
        gaps.append(
            GapItem(
                skill_id=str(req.skill_id),
                skill_name=req.skill.name,
                skill_slug=req.skill.slug,
                category=req.skill.category.name,
                required_level=req.required_level,
                current_level=current,
                gap=gap,
            )
        )
    gaps.sort(key=lambda g: g.gap, reverse=True)
    return gaps


def gap_to_dict(g: GapItem) -> dict:
    return {
        "skill": {
            "id": g.skill_id,
            "name": g.skill_name,
            "slug": g.skill_slug,
            "category": g.category,
        },
        "required_level": g.required_level,
        "current_level": g.current_level,
        "gap": g.gap,
    }
