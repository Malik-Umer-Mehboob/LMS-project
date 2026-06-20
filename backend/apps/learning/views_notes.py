from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from apps.accounts.permissions import AllowedEmailDomainPermission
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.courses.models import Course
from apps.learning.models import CourseNote, CourseTodo, Enrollment


class CourseWorkspaceView(APIView):
    """Personal notes and to-do list for a course the user is enrolled in."""

    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def _require_enrollment(self, user, course_id):
        if not Enrollment.objects.filter(user=user, course_id=course_id).exists():
            return None
        return Course.objects.get(pk=course_id)

    def get(self, request, course_id):
        course = self._require_enrollment(request.user, course_id)
        if not course:
            return Response({"error": {"message": "Not enrolled"}}, status=403)
        note, _ = CourseNote.objects.get_or_create(user=request.user, course=course)
        todos = CourseTodo.objects.filter(user=request.user, course=course)
        return Response({
            "course_id": str(course.id),
            "notes": note.body,
            "notes_updated_at": note.updated_at,
            "todos": [
                {
                    "id": str(t.id),
                    "text": t.text,
                    "is_done": t.is_done,
                    "display_order": t.display_order,
                }
                for t in todos
            ],
        })

    def patch(self, request, course_id):
        course = self._require_enrollment(request.user, course_id)
        if not course:
            return Response({"error": {"message": "Not enrolled"}}, status=403)
        if "notes" in request.data:
            note, _ = CourseNote.objects.get_or_create(user=request.user, course=course)
            note.body = request.data.get("notes", "")
            note.save(update_fields=["body", "updated_at"])
        return self.get(request, course_id)


class CourseTodoView(APIView):
    permission_classes = [IsAuthenticated, AllowedEmailDomainPermission]

    def post(self, request, course_id):
        if not Enrollment.objects.filter(user=request.user, course_id=course_id).exists():
            return Response({"error": {"message": "Not enrolled"}}, status=403)
        text = (request.data.get("text") or "").strip()
        if not text:
            return Response({"error": {"message": "Text required"}}, status=400)
        order = CourseTodo.objects.filter(user=request.user, course_id=course_id).count()
        todo = CourseTodo.objects.create(
            user=request.user,
            course_id=course_id,
            text=text[:500],
            display_order=order,
        )
        return Response({"id": str(todo.id), "text": todo.text, "is_done": todo.is_done}, status=201)

    def patch(self, request, course_id, todo_id):
        if not Enrollment.objects.filter(user=request.user, course_id=course_id).exists():
            return Response(status=403)
        try:
            todo = CourseTodo.objects.get(pk=todo_id, user=request.user, course_id=course_id)
        except CourseTodo.DoesNotExist:
            return Response(status=404)
        if "text" in request.data:
            todo.text = str(request.data["text"])[:500]
        if "is_done" in request.data:
            todo.is_done = bool(request.data["is_done"])
        todo.save()
        return Response({"id": str(todo.id), "text": todo.text, "is_done": todo.is_done})

    def delete(self, request, course_id, todo_id):
        if not Enrollment.objects.filter(user=request.user, course_id=course_id).exists():
            return Response(status=403)
        deleted, _ = CourseTodo.objects.filter(pk=todo_id, user=request.user, course_id=course_id).delete()
        return Response(status=204 if deleted else 404)
