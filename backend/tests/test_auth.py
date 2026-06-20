import io

import pytest
from PIL import Image
from rest_framework import status


@pytest.mark.django_db
class TestAuth:
    def test_register(self, api_client, department):
        res = api_client.post(
            "/api/v1/auth/register",
            {
                "email": "new@test.local",
                "password": "password1",
                "full_name": "New User",
                "department_id": str(department.id),
            },
            format="json",
        )
        assert res.status_code == status.HTTP_201_CREATED
        assert "access" in res.data
        assert res.data["user"]["email"] == "new@test.local"

    def test_register_duplicate_email(self, api_client, learner):
        res = api_client.post(
            "/api/v1/auth/register",
            {"email": learner.email, "password": "password1", "full_name": "Dup"},
            format="json",
        )
        assert res.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_disallowed_email_domain(self, api_client):
        res = api_client.post(
            "/api/v1/auth/register",
            {"email": "bad@other.com", "password": "password1", "full_name": "Bad"},
            format="json",
        )
        assert res.status_code == status.HTTP_400_BAD_REQUEST

    def test_register_weak_password(self, api_client):
        res = api_client.post(
            "/api/v1/auth/register",
            {"email": "weak@test.local", "password": "short", "full_name": "Weak"},
            format="json",
        )
        assert res.status_code == status.HTTP_400_BAD_REQUEST

    def test_login(self, api_client, learner):
        res = api_client.post(
            "/api/v1/auth/login",
            {"email": learner.email, "password": "learner1234"},
            format="json",
        )
        assert res.status_code == status.HTTP_200_OK
        assert "access" in res.data

    def test_me_requires_auth(self, api_client):
        res = api_client.get("/api/v1/auth/me")
        assert res.status_code == status.HTTP_401_UNAUTHORIZED

    def test_me_authenticated(self, api_client, learner):
        api_client.force_authenticate(user=learner)
        res = api_client.get("/api/v1/auth/me")
        assert res.status_code == status.HTTP_200_OK
        assert res.data["email"] == learner.email

    def test_learner_forbidden_on_user_list(self, api_client, learner):
        api_client.force_authenticate(user=learner)
        res = api_client.get("/api/v1/users/")
        assert res.status_code == status.HTTP_403_FORBIDDEN

    def test_admin_can_list_users(self, api_client, admin_user):
        api_client.force_authenticate(user=admin_user)
        res = api_client.get("/api/v1/users/")
        assert res.status_code == status.HTTP_200_OK
        assert "results" in res.data


@pytest.mark.django_db
class TestAvatar:
    def _make_image(self):
        buf = io.BytesIO()
        Image.new("RGB", (100, 100), color="red").save(buf, format="PNG")
        buf.seek(0)
        buf.name = "avatar.png"
        return buf

    def test_avatar_upload(self, api_client, learner):
        api_client.force_authenticate(user=learner)
        res = api_client.post(
            "/api/v1/users/me/avatar",
            {"avatar": self._make_image()},
            format="multipart",
        )
        assert res.status_code == status.HTTP_200_OK
        assert "/static/avatars/" in res.data["avatar_url"]
