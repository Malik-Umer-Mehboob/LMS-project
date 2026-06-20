from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import AllowedEmailDomainPermission
from apps.recruitment.models import Applicant, ApplicantReview, JobPosting


# ── Public Views (no auth at all) ─────────────────────────────────────────────


class PublicJobListView(APIView):
    permission_classes = []
    authentication_classes = []

    def get(self, request):
        jobs = JobPosting.objects.filter(is_active=True).order_by("-created_at")
        data = [
            {
                "id": str(j.id),
                "title": j.title,
                "department": j.department,
                "description": j.description,
                "deadline": j.deadline,
            }
            for j in jobs
        ]
        return Response(data)


class PublicApplyView(APIView):
    permission_classes = []
    authentication_classes = []

    def post(self, request):
        job_id = request.data.get("job_id")
        name = request.data.get("name", "").strip()
        email = request.data.get("email", "").strip()
        phone = request.data.get("phone", "").strip()
        resume_file = request.FILES.get("resume_file")

        if not all([job_id, name, email, resume_file]):
            return Response({"error": "job_id, name, email, and resume_file are required."}, status=400)

        # 1. Job must exist and be active
        job = get_object_or_404(JobPosting, pk=job_id, is_active=True)

        # 2. Duplicate check BEFORE insert
        if Applicant.objects.filter(job=job, email=email).exists():
            return Response(
                {"error": "You have already applied for this position."},
                status=400,
            )

        # 3. PDF only
        if resume_file.content_type != "application/pdf":
            return Response({"error": "Only PDF files are accepted."}, status=400)

        # 4. File size <= 5MB
        if resume_file.size > 5 * 1024 * 1024:
            return Response({"error": "File size must be under 5MB."}, status=400)

        # 5. Save
        Applicant.objects.create(
            job=job, name=name, email=email, phone=phone, resume_file=resume_file,
        )
        return Response(
            {"message": "Application received successfully."}, status=201
        )


# ── Protected Views ───────────────────────────────────────────────────────────


class JobListView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        if not request.user.has_role("admin", "manager"):
            return Response(status=403)
        jobs = JobPosting.objects.all().order_by("-created_at")
        data = [
            {
                "id": str(j.id),
                "title": j.title,
                "department": j.department,
                "description": j.description,
                "deadline": j.deadline,
                "is_active": j.is_active,
                "posted_by": j.posted_by.email if j.posted_by else None,
                "created_at": j.created_at,
            }
            for j in jobs
        ]
        return Response(data)

    def post(self, request):
        if not request.user.has_role("admin"):
            return Response(status=403)
        title = request.data.get("title", "").strip()
        department = request.data.get("department", "").strip()
        description = request.data.get("description", "").strip()
        deadline = request.data.get("deadline") or None
        if not all([title, department, description]):
            return Response(
                {"error": "title, department, and description are required."},
                status=400,
            )
        job = JobPosting.objects.create(
            title=title,
            department=department,
            description=description,
            deadline=deadline,
            posted_by=request.user,
        )
        return Response(
            {
                "id": str(job.id),
                "title": job.title,
                "department": job.department,
                "description": job.description,
                "deadline": job.deadline,
                "is_active": job.is_active,
                "created_at": job.created_at,
            },
            status=201,
        )


class JobDetailView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request, pk):
        if not request.user.has_role("admin", "manager"):
            return Response(status=403)
        job = get_object_or_404(JobPosting, pk=pk)
        return Response(
            {
                "id": str(job.id),
                "title": job.title,
                "department": job.department,
                "description": job.description,
                "deadline": job.deadline,
                "is_active": job.is_active,
                "posted_by": job.posted_by.email if job.posted_by else None,
                "created_at": job.created_at,
            }
        )

    def patch(self, request, pk):
        if not request.user.has_role("admin"):
            return Response(status=403)
        job = get_object_or_404(JobPosting, pk=pk)
        for field in ("title", "department", "description", "deadline", "is_active"):
            if field in request.data:
                setattr(job, field, request.data[field])
        job.save()
        return Response(
            {
                "id": str(job.id),
                "title": job.title,
                "department": job.department,
                "description": job.description,
                "deadline": job.deadline,
                "is_active": job.is_active,
                "posted_by": job.posted_by.email if job.posted_by else None,
                "created_at": job.created_at,
            }
        )


class JobApplicantListView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request, pk):
        if not request.user.has_role("admin", "manager"):
            return Response(status=403)
        job = get_object_or_404(JobPosting, pk=pk)
        # Any admin or manager sees ALL applicants — no department filtering
        applicants = Applicant.objects.filter(job=job, is_active=True).order_by("-applied_at")
        data = [
            {
                "id": str(a.id),
                "name": a.name,
                "email": a.email,
                "phone": a.phone,
                "applied_at": a.applied_at,
                "resume_file": request.build_absolute_uri(a.resume_file.url),
            }
            for a in applicants
        ]
        return Response(data)


class SuggestionsView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request, pk):
        if not request.user.has_role("admin", "manager"):
            return Response(status=403)
        current_job = get_object_or_404(JobPosting, pk=pk)
        # Past applicants rated >= 4 who have NOT applied to this job
        reviewed_ids = (
            ApplicantReview.objects.filter(
                rating__gte=4,
                applicant__is_active=True,
            )
            .exclude(applicant__job=current_job)
            .values_list("applicant_id", flat=True)
        )
        suggested = Applicant.objects.filter(id__in=reviewed_ids).select_related("job")
        # CRITICAL: NO [:N] cap
        data = []
        for a in suggested:
            best_review = (
                ApplicantReview.objects.filter(applicant=a, rating__gte=4)
                .order_by("-rating")
                .first()
            )
            data.append(
                {
                    "id": str(a.id),
                    "name": a.name,
                    "email": a.email,
                    "previous_job_title": a.job.title,
                    "rating": best_review.rating if best_review else None,
                }
            )
        return Response(data)


class ReviewView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def post(self, request, pk):
        if not request.user.has_role("admin", "manager"):
            return Response(status=403)
        applicant = get_object_or_404(Applicant, pk=pk)
        rating = request.data.get("rating")
        notes = request.data.get("notes", "")
        status_val = request.data.get("status", "Pending")
        if not rating or int(rating) not in range(1, 6):
            return Response({"error": "rating (1-5) is required."}, status=400)
        if status_val not in ("Pending", "Shortlisted", "Rejected"):
            return Response({"error": "status must be Pending, Shortlisted, or Rejected."}, status=400)
        # update_or_create: lookup = (applicant, reviewer), rest in defaults
        review, _ = ApplicantReview.objects.update_or_create(
            applicant=applicant,
            reviewer=request.user,
            defaults={
                "rating": int(rating),
                "notes": notes,
                "status": status_val,
            },
        )
        return Response(
            {
                "id": str(review.id),
                "rating": review.rating,
                "notes": review.notes,
                "status": review.status,
                "created_at": review.created_at,
            },
            status=200,
        )


class RejectEmailView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def post(self, request, pk):
        if not request.user.has_role("admin", "manager"):
            return Response(status=403)
        applicant = get_object_or_404(Applicant, pk=pk)
        try:
            send_mail(
                subject="Your Application at SentientAI",
                message=f"""Dear {applicant.name},

Thank you for applying for {applicant.job.title} at SentientAI. After careful consideration, we will not be moving forward with your application at this time. However, we were impressed with your profile and will keep your resume on file for future openings that may be a great fit.

We wish you all the best in your search.

Warm regards,
The SentientAI Team""",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[applicant.email],
                fail_silently=False,
            )
            return Response(
                {"message": "Rejection email sent successfully."}, status=200
            )
        except Exception:
            return Response(
                {"error": "Email could not be sent. Please try again or contact IT."},
                status=500,
            )
