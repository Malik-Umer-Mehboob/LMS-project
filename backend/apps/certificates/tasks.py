import base64
import io
from pathlib import Path

from django.conf import settings
from django.template.loader import render_to_string
from django.utils import timezone

try:
    from celery import shared_task
except ImportError:
    def shared_task(func):
        return func

try:
    from weasyprint import HTML
    HAS_WEASY = True
except ImportError:
    HAS_WEASY = False

import qrcode

from apps.certificates.models import Certificate
from apps.learning.models import Enrollment


def _next_serial():
    year = timezone.now().year
    count = Certificate.objects.filter(serial_number__startswith=f"LMS-{year}").count() + 1
    return f"LMS-{year}-{count:06d}"


@shared_task
def generate_certificate_task(enrollment_id):
    return generate_certificate(enrollment_id)


def generate_certificate(enrollment_id):
    enrollment = Enrollment.objects.select_related("user", "course").get(pk=enrollment_id)
    if Certificate.objects.filter(enrollment=enrollment).exists():
        return

    serial = _next_serial()
    verify_url = f"{settings.FRONTEND_URL}/verify/{serial}"

    qr = qrcode.make(verify_url)
    buf = io.BytesIO()
    qr.save(buf, format="PNG")
    qr_b64 = base64.b64encode(buf.getvalue()).decode()

    html = render_to_string(
        "certificates/certificate.html",
        {
            "user_name": enrollment.user.full_name,
            "course_title": enrollment.course.title,
            "completion_date": (enrollment.completed_at or timezone.now()).strftime("%B %d, %Y"),
            "serial_number": serial,
            "qr_data_uri": f"data:image/png;base64,{qr_b64}",
            "institution": "LMS Data Academy",
        },
    )

    cert_dir = settings.STORAGE_PATH / "certificates"
    cert_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = cert_dir / f"{serial}.pdf"
    rel_path = f"certificates/{serial}.pdf"

    if HAS_WEASY:
        HTML(string=html).write_pdf(str(pdf_path))
    else:
        pdf_path.write_text(html)  # fallback for dev without WeasyPrint

    Certificate.objects.create(
        user=enrollment.user,
        course=enrollment.course,
        enrollment=enrollment,
        serial_number=serial,
        pdf_path=rel_path,
    )

    from apps.gamification.services import award_points, create_notification, check_and_award_badges

    award_points(str(enrollment.user_id), 100, "certificate", "enrollment", enrollment_id)
    create_notification(
        str(enrollment.user_id),
        "certificate_issued",
        f"Certificate issued: {enrollment.course.title}",
        f"Your certificate {serial} is ready to download.",
        f"/my-learning/certificates",
    )
    check_and_award_badges(str(enrollment.user_id))
