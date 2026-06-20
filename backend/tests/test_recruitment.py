"""
Recruitment module tests.
"""
from unittest.mock import patch

import pytest
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import Role, UserRole
from apps.recruitment.models import Applicant, ApplicantReview, JobPosting

User = get_user_model()

NONEXISTENT_UUID = "00000000-0000-0000-0000-000000000099"


# ── Helpers ───────────────────────────────────────────────────────────────────


def make_user(email, password="Pass1234!", roles=("learner",), is_superuser=False, **kw):
    u = User.objects.create_user(
        email=email, password=password,
        full_name=kw.pop("full_name", "Test User"), **kw,
    )
    if is_superuser:
        u.is_superuser = True
        u.is_staff = True
        u.save()
    for role_name in roles:
        role, _ = Role.objects.get_or_create(name=role_name)
        UserRole.objects.get_or_create(user=u, role=role)
    return u


def client_for(user):
    c = APIClient()
    c.force_authenticate(user=user)
    return c


def make_job(title="Backend Engineer", department="Engineering", active=True, posted_by=None):
    return JobPosting.objects.create(
        title=title, department=department,
        description="Job description", is_active=active,
        posted_by=posted_by,
    )


def make_pdf(name="resume.pdf", size=1024):
    """Create a small valid-looking PDF file."""
    content = b"%PDF-1.4 " + b"0" * max(size - 9, 0)
    return SimpleUploadedFile(name, content, content_type="application/pdf")


def make_non_pdf(name="resume.docx"):
    return SimpleUploadedFile(
        name, b"not a pdf",
        content_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


def make_large_pdf(name="big.pdf"):
    """Create a PDF > 5MB."""
    content = b"%PDF-1.4 " + b"0" * (6 * 1024 * 1024)
    return SimpleUploadedFile(name, content, content_type="application/pdf")


# ═══════════════════════════════════════════════════════════════════════════════
# PUBLIC SUBMISSION TESTS
# ═══════════════════════════════════════════════════════════════════════════════


@pytest.mark.django_db
class TestPublicApply:

    def test_public_apply_valid_pdf(self):
        job = make_job()
        res = APIClient().post("/api/public/apply/", {
            "job_id": str(job.id),
            "name": "Alice Test",
            "email": "alice@gmail.com",
            "resume_file": make_pdf(),
        }, format="multipart")
        assert res.status_code == status.HTTP_201_CREATED
        assert res.data["message"] == "Application received successfully."

    def test_public_apply_duplicate_email_same_job(self):
        job = make_job()
        Applicant.objects.create(
            job=job, name="Alice", email="alice@gmail.com",
            resume_file="resumes/old.pdf",
        )
        res = APIClient().post("/api/public/apply/", {
            "job_id": str(job.id),
            "name": "Alice Again",
            "email": "alice@gmail.com",
            "resume_file": make_pdf(),
        }, format="multipart")
        assert res.status_code == status.HTTP_400_BAD_REQUEST
        assert "already applied" in res.data["error"]

    def test_public_apply_non_pdf_file(self):
        job = make_job()
        res = APIClient().post("/api/public/apply/", {
            "job_id": str(job.id),
            "name": "Bob",
            "email": "bob@gmail.com",
            "resume_file": make_non_pdf(),
        }, format="multipart")
        assert res.status_code == status.HTTP_400_BAD_REQUEST
        assert "PDF" in res.data["error"]

    def test_public_apply_file_over_5mb(self):
        job = make_job()
        res = APIClient().post("/api/public/apply/", {
            "job_id": str(job.id),
            "name": "Charlie",
            "email": "charlie@gmail.com",
            "resume_file": make_large_pdf(),
        }, format="multipart")
        assert res.status_code == status.HTTP_400_BAD_REQUEST
        assert "5MB" in res.data["error"]

    def test_public_apply_no_auth_header_gmail_email(self):
        """Confirms auth bypass — gmail user with NO token gets 201."""
        job = make_job()
        client = APIClient()
        res = client.post("/api/public/apply/", {
            "job_id": str(job.id),
            "name": "NoAuth User",
            "email": "noauth@gmail.com",
            "phone": "555-1234",
            "resume_file": make_pdf(),
        }, format="multipart")
        assert res.status_code == status.HTTP_201_CREATED

    def test_public_apply_inactive_job(self):
        job = make_job(active=False)
        res = APIClient().post("/api/public/apply/", {
            "job_id": str(job.id),
            "name": "Dave",
            "email": "dave@gmail.com",
            "resume_file": make_pdf(),
        }, format="multipart")
        assert res.status_code == status.HTTP_404_NOT_FOUND


# ═══════════════════════════════════════════════════════════════════════════════
# PROTECTED ENDPOINT AUTH TESTS
# ═══════════════════════════════════════════════════════════════════════════════


@pytest.mark.django_db
class TestProtectedAuth:

    def test_review_unauthenticated(self):
        job = make_job()
        applicant = Applicant.objects.create(
            job=job, name="Test", email="test@example.com",
            resume_file="resumes/test.pdf",
        )
        res = APIClient().post(
            f"/api/v1/recruitment/applicants/{applicant.id}/review/",
            {"rating": 4, "notes": "Good", "status": "Shortlisted"},
            format="json",
        )
        assert res.status_code == status.HTTP_401_UNAUTHORIZED

    def test_review_learner_role(self):
        learner = make_user("learner_rec@test.local", roles=("learner",))
        job = make_job()
        applicant = Applicant.objects.create(
            job=job, name="Test", email="test@example.com",
            resume_file="resumes/test.pdf",
        )
        res = client_for(learner).post(
            f"/api/v1/recruitment/applicants/{applicant.id}/review/",
            {"rating": 4, "notes": "Good", "status": "Shortlisted"},
            format="json",
        )
        assert res.status_code == status.HTTP_403_FORBIDDEN

    def test_review_instructor_role(self):
        instructor = make_user("instructor_rec@test.local", roles=("instructor",))
        job = make_job()
        applicant = Applicant.objects.create(
            job=job, name="Test", email="test@example.com",
            resume_file="resumes/test.pdf",
        )
        res = client_for(instructor).post(
            f"/api/v1/recruitment/applicants/{applicant.id}/review/",
            {"rating": 4, "notes": "Good", "status": "Shortlisted"},
            format="json",
        )
        assert res.status_code == status.HTTP_403_FORBIDDEN


# ═══════════════════════════════════════════════════════════════════════════════
# SUGGESTION TESTS
# ═══════════════════════════════════════════════════════════════════════════════


@pytest.mark.django_db
class TestSuggestions:

    def _setup(self):
        admin = make_user("sug_admin@test.local", roles=("admin",), is_superuser=True)
        return admin

    def test_suggestions_excludes_rating_below_4(self):
        admin = self._setup()
        old_job = make_job(title="Old Job")
        new_job = make_job(title="New Job")
        applicant = Applicant.objects.create(
            job=old_job, name="Low Rated", email="low@example.com",
            resume_file="resumes/low.pdf",
        )
        ApplicantReview.objects.create(
            applicant=applicant, reviewer=admin, rating=3,
            notes="Average", status="Pending",
        )
        res = client_for(admin).get(f"/api/v1/recruitment/jobs/{new_job.id}/suggestions/")
        assert res.status_code == 200
        ids = [item["id"] for item in res.data]
        assert str(applicant.id) not in ids

    def test_suggestions_includes_rating_4_and_above(self):
        admin = self._setup()
        old_job = make_job(title="Old Job 2")
        new_job = make_job(title="New Job 2")
        applicant = Applicant.objects.create(
            job=old_job, name="High Rated", email="high@example.com",
            resume_file="resumes/high.pdf",
        )
        ApplicantReview.objects.create(
            applicant=applicant, reviewer=admin, rating=4,
            notes="Great", status="Shortlisted",
        )
        res = client_for(admin).get(f"/api/v1/recruitment/jobs/{new_job.id}/suggestions/")
        assert res.status_code == 200
        ids = [item["id"] for item in res.data]
        assert str(applicant.id) in ids

    def test_suggestions_no_cap(self):
        """Create 10 rated applicants, assert all 10 are returned."""
        admin = self._setup()
        old_job = make_job(title="Bulk Old Job")
        new_job = make_job(title="Bulk New Job")
        for i in range(10):
            a = Applicant.objects.create(
                job=old_job, name=f"Candidate {i}",
                email=f"cand{i}@example.com",
                resume_file=f"resumes/cand{i}.pdf",
            )
            ApplicantReview.objects.create(
                applicant=a, reviewer=admin, rating=5,
                notes="Excellent", status="Shortlisted",
            )
        res = client_for(admin).get(f"/api/v1/recruitment/jobs/{new_job.id}/suggestions/")
        assert res.status_code == 200
        assert len(res.data) == 10


# ═══════════════════════════════════════════════════════════════════════════════
# REJECTION EMAIL TESTS
# ═══════════════════════════════════════════════════════════════════════════════


@pytest.mark.django_db
class TestRejectEmail:

    def test_reject_email_smtp_failure_returns_clean_500(self):
        admin = make_user("rej_admin@test.local", roles=("admin",), is_superuser=True)
        job = make_job()
        applicant = Applicant.objects.create(
            job=job, name="Rejected", email="rejected@example.com",
            resume_file="resumes/rej.pdf",
        )
        with patch("apps.recruitment.views.send_mail", side_effect=Exception("SMTP down")):
            res = client_for(admin).post(
                f"/api/v1/recruitment/applicants/{applicant.id}/reject-email/",
            )
        assert res.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert "Email could not be sent" in res.data["error"]


# ═══════════════════════════════════════════════════════════════════════════════
# 404 TESTS
# ═══════════════════════════════════════════════════════════════════════════════


@pytest.mark.django_db
class Test404s:

    def _admin(self):
        return make_user("t404_admin@test.local", roles=("admin",), is_superuser=True)

    def test_job_bad_uuid(self):
        res = client_for(self._admin()).get(
            f"/api/v1/recruitment/jobs/{NONEXISTENT_UUID}/"
        )
        assert res.status_code == 404

    def test_applicant_bad_uuid(self):
        res = client_for(self._admin()).get(
            f"/api/v1/recruitment/jobs/{NONEXISTENT_UUID}/applicants/"
        )
        assert res.status_code == 404

    def test_review_bad_applicant_uuid(self):
        res = client_for(self._admin()).post(
            f"/api/v1/recruitment/applicants/{NONEXISTENT_UUID}/review/",
            {"rating": 4, "notes": "Test", "status": "Pending"},
            format="json",
        )
        assert res.status_code == 404
