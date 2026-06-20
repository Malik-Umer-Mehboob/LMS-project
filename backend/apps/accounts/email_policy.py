from django.conf import settings


def allowed_email_domains():
    raw = getattr(settings, "ALLOWED_EMAIL_DOMAINS", "sentientai.com")
    if isinstance(raw, str):
        return [d.strip().lower() for d in raw.split(",") if d.strip()]
    return [str(d).strip().lower() for d in raw]


def email_domain(email: str) -> str:
    return email.lower().split("@")[-1] if "@" in email else ""


def is_allowed_email(email: str) -> bool:
    domain = email_domain(email)
    return domain in allowed_email_domains()


def email_domain_error_message() -> str:
    domains = ", ".join(f"@{d}" for d in allowed_email_domains())
    return f"Access is restricted to SentientAI employee accounts ({domains})."
