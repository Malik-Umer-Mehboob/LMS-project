from django.urls import path
from apps.manager import views

urlpatterns = [
    path("manager/team", views.TeamView.as_view()),
    path("manager/team/overview", views.TeamOverviewView.as_view()),
    path("manager/assignments", views.ManagerAssignView.as_view()),
    path("manager/nudges", views.ManagerNudgeView.as_view()),
    path("manager/reports/skill-gap-heatmap", views.SkillGapHeatmapView.as_view()),
    path("manager/reports/course-progress-heatmap", views.CourseProgressHeatmapView.as_view()),
    path("manager/team/completions", views.TeamCompletionsView.as_view()),
]
