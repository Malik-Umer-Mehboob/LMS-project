from django.urls import path
from apps.analytics import views

urlpatterns = [
    path("admin/analytics/overview", views.AnalyticsOverviewView.as_view()),
    path("admin/audit-logs", views.AuditLogsView.as_view()),
]
