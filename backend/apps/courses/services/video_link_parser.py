"""Parse external video URLs — no external API calls."""
import re
from dataclasses import dataclass
from urllib.parse import urlparse


@dataclass
class ParsedVideo:
    provider: str
    external_video_id: str | None
    embed_url: str
    thumbnail_url: str | None
    supports_progress_tracking: bool


BLOCKED_SCHEMES = {"javascript", "data", "file"}
VIDEO_EXTENSIONS = (".mp4", ".webm", ".mov")


def _validate_url(url: str) -> str:
    url = url.strip()
    parsed = urlparse(url)
    if parsed.scheme.lower() in BLOCKED_SCHEMES:
        raise ValueError("Invalid URL scheme")
    if parsed.scheme not in ("https", "http"):
        raise ValueError("URL must use https://")
    if parsed.scheme == "http" and not url.endswith(VIDEO_EXTENSIONS):
        raise ValueError("http:// only allowed for direct video files in dev")
    return url


def parse_video_url(source_url: str) -> ParsedVideo:
    url = _validate_url(source_url)
    lower = url.lower()

    # YouTube
    yt_patterns = [
        r"(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/shorts/|youtube\.com/embed/)([a-zA-Z0-9_-]{11})",
    ]
    for pat in yt_patterns:
        m = re.search(pat, url, re.I)
        if m:
            vid = m.group(1)
            return ParsedVideo(
                provider="youtube",
                external_video_id=vid,
                embed_url=f"https://www.youtube.com/embed/{vid}?enablejsapi=1&rel=0",
                thumbnail_url=f"https://img.youtube.com/vi/{vid}/hqdefault.jpg",
                supports_progress_tracking=True,
            )

    # Vimeo
    vm = re.search(r"vimeo\.com/(?:video/)?(\d+)", url, re.I) or re.search(
        r"player\.vimeo\.com/video/(\d+)", url, re.I
    )
    if vm:
        vid = vm.group(1)
        return ParsedVideo(
            provider="vimeo",
            external_video_id=vid,
            embed_url=f"https://player.vimeo.com/video/{vid}",
            thumbnail_url=None,
            supports_progress_tracking=True,
        )

    # Google Drive
    gd = re.search(r"drive\.google\.com/file/d/([a-zA-Z0-9_-]+)", url, re.I)
    if gd:
        vid = gd.group(1)
        return ParsedVideo(
            provider="gdrive",
            external_video_id=vid,
            embed_url=f"https://drive.google.com/file/d/{vid}/preview",
            thumbnail_url=None,
            supports_progress_tracking=False,
        )

    # Loom
    lm = re.search(r"loom\.com/share/([a-zA-Z0-9]+)", url, re.I)
    if lm:
        vid = lm.group(1)
        return ParsedVideo(
            provider="loom",
            external_video_id=vid,
            embed_url=f"https://www.loom.com/embed/{vid}",
            thumbnail_url=None,
            supports_progress_tracking=False,
        )

    # Direct video
    if lower.endswith(VIDEO_EXTENSIONS):
        return ParsedVideo(
            provider="direct",
            external_video_id=None,
            embed_url=url,
            thumbnail_url=None,
            supports_progress_tracking=True,
        )

    return ParsedVideo(
        provider="other",
        external_video_id=None,
        embed_url=url,
        thumbnail_url=None,
        supports_progress_tracking=False,
    )
