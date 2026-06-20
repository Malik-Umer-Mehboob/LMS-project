"""Re-parse and update embed URLs for all lesson videos (fixes dead YouTube links)."""
from django.core.management.base import BaseCommand

from apps.accounts.management.commands.seed_content import COURSES
from apps.courses.models import Course, Lesson, LessonContentVideo
from apps.courses.services.video_link_parser import parse_video_url


class Command(BaseCommand):
    help = "Refresh lesson video embed URLs from seed_content COURSES definitions"

    def handle(self, *args, **options):
        updated = 0
        for course_data in COURSES:
            course = Course.objects.filter(slug=course_data["slug"]).first()
            if not course:
                continue
            mod = course.modules.order_by("display_order").first()
            if not mod:
                continue
            for i, (title, ctype, content) in enumerate(course_data["lessons"]):
                if ctype != "video":
                    continue
                lesson = mod.lessons.filter(display_order=i).first()
                if not lesson:
                    continue
                try:
                    parsed = parse_video_url(content)
                    LessonContentVideo.objects.update_or_create(
                        lesson=lesson,
                        defaults={
                            "source_url": content,
                            "provider": parsed.provider,
                            "embed_url": parsed.embed_url,
                            "thumbnail_url": parsed.thumbnail_url or "",
                            "supports_progress_tracking": parsed.supports_progress_tracking,
                        },
                    )
                    updated += 1
                    self.stdout.write(f"  OK {course.slug} / {title}")
                except Exception as e:
                    self.stdout.write(self.style.WARNING(f"  Skip {title}: {e}"))
        self.stdout.write(self.style.SUCCESS(f"Updated {updated} lesson video(s)."))
