from django.urls import path
from apps.certificates import views

urlpatterns = [
    path("certificates/me", views.MyCertificatesView.as_view()),
    path("certificates/<uuid:pk>/download", views.CertificateDownloadView.as_view()),
    path("verify/<str:serial>", views.VerifyView.as_view()),
]
