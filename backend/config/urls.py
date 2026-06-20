from django.contrib import admin
from django.urls import include, path
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include("apps.accounts.urls_auth")),
    path("api/v1/users/", include("apps.accounts.urls_users")),
    path("api/v1/", include("apps.skills.urls")),
    path("api/v1/", include("apps.courses.urls")),
    path("api/v1/", include("apps.learning.urls")),
    path("api/v1/", include("apps.external.urls")),
    path("api/v1/", include("apps.certificates.urls")),
    path("api/v1/", include("apps.gamification.urls")),
    path("api/v1/", include("apps.manager.urls")),
    path("api/v1/", include("apps.analytics.urls")),
    path("health/", include("apps.core.urls")),
    path("ready/", include("apps.core.urls_ready")),
    path("api/v1/recruitment/", include("apps.recruitment.urls")),
    path("api/public/", include("apps.recruitment.public_urls")),
]

if settings.DEBUG:
    urlpatterns += static("/static/avatars/", document_root=settings.STORAGE_PATH / "avatars")
    urlpatterns += static("/static/covers/", document_root=settings.STORAGE_PATH / "covers")
    urlpatterns += static("/static/badges/", document_root=settings.STORAGE_PATH / "badges")
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
