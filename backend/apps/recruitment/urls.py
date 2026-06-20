from django.urls import path
from apps.recruitment import views

urlpatterns = [
    path("jobs/", views.JobListView.as_view()),
    path("jobs/<uuid:pk>/", views.JobDetailView.as_view()),
    path("jobs/<uuid:pk>/applicants/", views.JobApplicantListView.as_view()),
    path("jobs/<uuid:pk>/suggestions/", views.SuggestionsView.as_view()),
    path("applicants/<uuid:pk>/review/", views.ReviewView.as_view()),
    path("applicants/<uuid:pk>/reject-email/", views.RejectEmailView.as_view()),
]
