from django.urls import path
from apps.learning import views
from apps.learning import views_notes

urlpatterns = [
    path("lessons/<uuid:lesson_id>/detail", views.LessonDetailView.as_view()),
    path("courses/<uuid:course_id>/enroll", views.EnrollView.as_view()),
    path("users/me/enrollments", views.MyEnrollmentsView.as_view()),
    path("lessons/<uuid:lesson_id>/progress", views.LessonProgressView.as_view()),
    path("lessons/<uuid:lesson_id>/complete", views.CompleteLessonView.as_view()),
    path("courses/<uuid:course_id>/my-progress", views.CourseProgressView.as_view()),
    path("lessons/<uuid:lesson_id>/quiz", views.QuizDetailView.as_view()),
    path("quizzes/<uuid:quiz_id>/attempts/start", views.QuizStartView.as_view()),
    path("quiz-attempts/<uuid:attempt_id>/submit", views.QuizSubmitView.as_view()),
    path("lessons/<uuid:lesson_id>/assignment", views.AssignmentView.as_view()),
    path("assignments/<uuid:assignment_id>/submissions", views.SubmissionCreateView.as_view()),
    path("submissions/<uuid:pk>/file", views.SubmissionFileView.as_view()),
    path("instructor/submissions", views.InstructorSubmissionsView.as_view()),
    path("submissions/<uuid:pk>/grade", views.GradeSubmissionView.as_view()),
    path("courses/<uuid:course_id>/workspace", views_notes.CourseWorkspaceView.as_view()),
    path("courses/<uuid:course_id>/todos", views_notes.CourseTodoView.as_view()),
    path("courses/<uuid:course_id>/todos/<uuid:todo_id>", views_notes.CourseTodoView.as_view()),
]
