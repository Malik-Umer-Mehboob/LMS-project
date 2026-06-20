import secrets
import uuid as uuid_mod
from pathlib import Path

from django.conf import settings
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsAdmin, AllowedEmailDomainPermission
from apps.courses.models import (
    Course, CoursePrerequisite, CourseSkill, Lesson, LessonContentArticle,
    LessonContentVideo, Module, Track,
)
from apps.courses.services.video_link_parser import ParsedVideo, parse_video_url


def _course_detail(course):
    modules = []
    for m in course.modules.all():
        lessons = [
            {
                "id": str(l.id),
                "title": l.title,
                "content_type": l.content_type,
                "duration_minutes": l.duration_minutes,
                "is_preview": l.is_preview,
                "display_order": l.display_order,
            }
            for l in m.lessons.all()
        ]
        modules.append({"id": str(m.id), "title": m.title, "display_order": m.display_order, "lessons": lessons})
    return {
        "id": str(course.id),
        "title": course.title,
        "slug": course.slug,
        "summary": course.summary,
        "description_markdown": course.description_markdown,
        "cover_image_url": course.cover_image_url,
        "difficulty": course.difficulty,
        "estimated_minutes": course.estimated_minutes,
        "is_published": course.is_published,
        "instructor": course.instructor.full_name if course.instructor else None,
        "track_id": str(course.track_id) if course.track_id else None,
        "modules": modules,
        "skills": [{"skill_id": str(cs.skill_id), "level_taught": cs.level_taught} for cs in course.course_skills.select_related("skill")],
    }


def _can_edit_course(user, course):
    return user.has_role("admin") or (user.has_role("instructor") and course.instructor_id == user.id)


class TrackListView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        tracks = Track.objects.filter(is_published=True)
        return Response([{"id": str(t.id), "title": t.title, "slug": t.slug, "description": t.description} for t in tracks])


class CourseListView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        qs = Course.objects.filter(deleted_at__isnull=True).select_related("instructor", "track")
        if not request.user.has_role("admin", "instructor"):
            qs = qs.filter(is_published=True)
        q = request.query_params.get("q")
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(summary__icontains=q) | Q(description_markdown__icontains=q))
        for key in ("difficulty", "track"):
            if request.query_params.get(key):
                kw = {f"{key}__slug" if key == "track" else key: request.query_params[key]}
                if key == "track":
                    qs = qs.filter(track__slug=request.query_params[key])
                else:
                    qs = qs.filter(**{key: request.query_params[key]})
        return Response([_course_detail(c) for c in qs[:50]])

    def post(self, request):
        if not request.user.has_role("admin", "instructor"):
            return Response(status=403)
        course = Course.objects.create(
            title=request.data["title"],
            slug=request.data.get("slug", request.data["title"].lower().replace(" ", "-")[:50]),
            summary=request.data.get("summary", ""),
            description_markdown=request.data.get("description_markdown", ""),
            difficulty=request.data.get("difficulty", "beginner"),
            instructor=request.user,
            estimated_minutes=request.data.get("estimated_minutes", 60),
        )
        return Response(_course_detail(course), status=201)


class CourseDetailView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request, slug):
        course = Course.objects.filter(slug=slug, deleted_at__isnull=True).select_related("instructor").prefetch_related(
            "modules__lessons", "course_skills"
        ).first()
        if not course:
            return Response(status=404)
        if not course.is_published and not _can_edit_course(request.user, course):
            return Response(status=404)
        return Response(_course_detail(course))


class VideoPreviewView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def post(self, request):
        try:
            parsed = parse_video_url(request.data["source_url"])
        except ValueError as e:
            return Response({"error": {"message": str(e)}}, status=400)
        return Response({
            "provider": parsed.provider,
            "embed_url": parsed.embed_url,
            "thumbnail_url": parsed.thumbnail_url,
            "supports_progress_tracking": parsed.supports_progress_tracking,
        })


class LessonVideoView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def post(self, request, lesson_id):
        if not request.user.has_role("instructor", "admin"):
            return Response({"error": {"message": "Instructor or admin required"}}, status=403)
        parsed = parse_video_url(request.data["source_url"])
        lesson = get_object_or_404(Lesson, pk=lesson_id)
        LessonContentVideo.objects.update_or_create(
            lesson=lesson,
            defaults={
                "source_url": request.data["source_url"],
                "provider": parsed.provider,
                "external_video_id": parsed.external_video_id or "",
                "embed_url": parsed.embed_url,
                "thumbnail_url": parsed.thumbnail_url or "",
                "duration_seconds": request.data.get("duration_seconds"),
                "supports_progress_tracking": parsed.supports_progress_tracking,
                "transcript_markdown": request.data.get("transcript", ""),
            },
        )
        return Response({"provider": parsed.provider, "embed_url": parsed.embed_url})



class SearchView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def get(self, request):
        q = request.query_params.get("q", "")
        qs = Course.objects.filter(is_published=True, deleted_at__isnull=True).filter(
            Q(title__icontains=q) | Q(summary__icontains=q)
        )[:20]
        return Response([{"slug": c.slug, "title": c.title, "summary": c.summary} for c in qs])
