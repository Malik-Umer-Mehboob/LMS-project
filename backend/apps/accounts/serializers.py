from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password

from apps.accounts.email_policy import email_domain_error_message, is_allowed_email
from apps.accounts.models import Department, Role, User, UserRole


class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields = ("id", "name", "slug")


class RoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ("id", "name")


class UserSerializer(serializers.ModelSerializer):
    department = DepartmentSerializer(read_only=True)
    roles = serializers.SerializerMethodField()
    job_role_id = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "full_name",
            "avatar_url",
            "department",
            "job_title",
            "manager_id",
            "job_role_id",
            "is_active",
            "roles",
            "created_at",
        )
        read_only_fields = ("id", "email", "created_at")

    def get_roles(self, obj):
        return obj.role_names

    def get_job_role_id(self, obj):
        return str(obj.job_role_id) if obj.job_role_id else None


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    department_id = serializers.UUIDField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = ("email", "password", "full_name", "department_id")

    def validate_password(self, value):
        validate_password(value)
        return value

    def validate_email(self, value):
        email = value.lower()
        if not is_allowed_email(email):
            raise serializers.ValidationError(email_domain_error_message())
        return email

    def create(self, validated_data):
        department_id = validated_data.pop("department_id", None)
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        if department_id:
            user.department_id = department_id
        user.save()
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate_email(self, value):
        return value.lower()


class UserAdminSerializer(serializers.ModelSerializer):
    roles = serializers.ListField(child=serializers.CharField(), required=False)
    department_id = serializers.UUIDField(required=False, allow_null=True)
    manager_id = serializers.UUIDField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "full_name",
            "avatar_url",
            "department_id",
            "job_title",
            "manager_id",
            "job_role",
            "is_active",
            "roles",
        )
        read_only_fields = ("id", "email")

    def update(self, instance, validated_data):
        roles = validated_data.pop("roles", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if roles is not None:
            instance.roles.all().delete()
            for role_name in roles:
                role, _ = Role.objects.get_or_create(name=role_name)
                UserRole.objects.create(user=instance, role=role)
        return instance

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data["roles"] = instance.role_names
        return data
