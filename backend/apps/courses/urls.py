from django.urls import path
from apps.courses import views

urlpatterns = [
    path("tracks", views.TrackListView.as_view()),
    path("courses", views.CourseListView.as_view()),
    path("courses/<slug:slug>", views.CourseDetailView.as_view()),
    path("lessons/preview-video", views.VideoPreviewView.as_view()),
    path("lessons/<uuid:lesson_id>/video", views.LessonVideoView.as_view()),
    path("search", views.SearchView.as_view()),
]
