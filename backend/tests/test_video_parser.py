import pytest
from apps.courses.services.video_link_parser import parse_video_url


class TestVideoLinkParser:
    def test_youtube(self):
        p = parse_video_url("https://www.youtube.com/watch?v=dQw4w9WgXcQ")
        assert p.provider == "youtube"
        assert "embed" in p.embed_url
        assert p.supports_progress_tracking

    def test_vimeo(self):
        p = parse_video_url("https://vimeo.com/1084537")
        assert p.provider == "vimeo"

    def test_gdrive(self):
        p = parse_video_url("https://drive.google.com/file/d/abc123/view")
        assert p.provider == "gdrive"
        assert not p.supports_progress_tracking

    def test_javascript_rejected(self):
        with pytest.raises(ValueError):
            parse_video_url("javascript:alert(1)")

    def test_direct_mp4(self):
        p = parse_video_url("https://cdn.example.com/video.mp4")
        assert p.provider == "direct"
