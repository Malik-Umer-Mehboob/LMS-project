import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.accounts.models import Department, Role, UserRole

User = get_user_model()


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def department(db):
    return Department.objects.create(name="Data Analytics", slug="data-analytics")


@pytest.fixture
def learner(db, department):
    user = User.objects.create_user(
        email="learner@test.local",
        password="learner1234",
        full_name="Test Learner",
        department=department,
    )
    role = Role.objects.get(name="learner")
    UserRole.objects.get_or_create(user=user, role=role)
    return user


@pytest.fixture
def admin_user(db):
    user = User.objects.create_user(
        email="admin@test.local",
        password="admin1234",
        full_name="Test Admin",
        is_staff=True,
        is_superuser=True,
    )
    role, _ = Role.objects.get_or_create(name="admin")
    UserRole.objects.get_or_create(user=user, role=role)
    return user
