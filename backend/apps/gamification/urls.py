from django.urls import path
from apps.gamification import views

urlpatterns = [
    path("leaderboard", views.LeaderboardView.as_view()),
    path("notifications", views.NotificationsView.as_view()),
    path("users/me/gamification", views.MyGamificationView.as_view()),
    path("admin/auto-assignment-rules", views.AutoAssignmentRulesView.as_view()),
]
