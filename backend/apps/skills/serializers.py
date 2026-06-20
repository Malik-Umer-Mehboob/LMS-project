from rest_framework import serializers

from apps.skills.models import JobRole, RoleSkillRequirement, Skill, SkillCategory, UserSkill


class SkillCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SkillCategory
        fields = ("id", "name", "slug", "display_order")


class SkillSerializer(serializers.ModelSerializer):
    category = SkillCategorySerializer(read_only=True)
    category_id = serializers.UUIDField(write_only=True, required=False)

    class Meta:
        model = Skill
        fields = ("id", "name", "slug", "category", "category_id", "description", "icon_name", "is_active")


class JobRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = JobRole
        fields = ("id", "name", "slug", "description")


class RoleSkillRequirementSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)
    skill_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = RoleSkillRequirement
        fields = ("id", "skill", "skill_id", "required_level", "weight")


class UserSkillSerializer(serializers.ModelSerializer):
    skill = SkillSerializer(read_only=True)

    class Meta:
        model = UserSkill
        fields = ("id", "skill", "self_rated_level", "verified_level", "verified_at", "last_updated")
