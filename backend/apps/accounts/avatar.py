from pathlib import Path

from django.conf import settings
from PIL import Image


ALLOWED_FORMATS = {"JPEG": "jpg", "PNG": "png", "WEBP": "webp"}


def save_avatar(user, uploaded_file):
    if uploaded_file.size > settings.MAX_AVATAR_SIZE:
        raise ValueError("Avatar must be 2 MB or smaller.")

    img = Image.open(uploaded_file)
    fmt = (img.format or "").upper()
    if fmt not in ALLOWED_FORMATS:
        raise ValueError("Avatar must be JPG, PNG, or WebP.")

    avatars_dir = settings.STORAGE_PATH / "avatars"
    avatars_dir.mkdir(parents=True, exist_ok=True)

    ext = ALLOWED_FORMATS[fmt]
    filename = f"{user.id}.{ext}"
    filepath = avatars_dir / filename

    if fmt == "JPEG":
        img = img.convert("RGB")
        img.save(filepath, "JPEG", quality=85)
    elif fmt == "PNG":
        img.save(filepath, "PNG")
    else:
        img.save(filepath, "WEBP", quality=85)

    url = f"/static/avatars/{filename}"
    user.avatar_url = url
    user.save(update_fields=["avatar_url", "updated_at"])
    return url
