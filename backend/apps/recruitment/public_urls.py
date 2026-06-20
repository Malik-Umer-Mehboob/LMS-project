from django.urls import path
from apps.recruitment import views

urlpatterns = [
    path("jobs/", views.PublicJobListView.as_view()),
    path("apply/", views.PublicApplyView.as_view()),
]
