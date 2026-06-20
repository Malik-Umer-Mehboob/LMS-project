from django.urls import path

from apps.skills import views

urlpatterns = [
    path("skills", views.SkillListView.as_view()),
    path("skills/<uuid:pk>", views.SkillDetailView.as_view()),
    path("skill-categories", views.SkillCategoryListView.as_view()),
    path("job-roles", views.JobRoleListView.as_view()),
    path("job-roles/<uuid:pk>/requirements", views.JobRoleRequirementsView.as_view()),
    path("users/me/skills", views.MySkillsView.as_view()),
    path("users/me/skills/<uuid:skill_id>", views.MySkillRateView.as_view()),
    path("users/<uuid:user_id>/skill-gap", views.SkillGapView.as_view()),
    path("users/<uuid:user_id>/skills/<uuid:skill_id>/verify", views.VerifySkillView.as_view()),
]
