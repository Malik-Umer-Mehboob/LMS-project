from django.urls import path
from apps.external import views

urlpatterns = [
    path("users/me/external-learning", views.ExternalLearningListView.as_view()),
    path("users/me/external-learning/<uuid:item_id>/skills", views.ExternalLearningSkillsView.as_view()),
    path("users/me/external-certifications", views.ExternalCertListView.as_view()),
    path("users/<uuid:user_id>/learning-timeline", views.LearningTimelineView.as_view()),
]
