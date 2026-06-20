from django.http import JsonResponse
from django.db import connection
from django.core.cache import cache
from django.urls import path


def health_check(request):
    db_ok = True
    try:
        connection.ensure_connection()
    except Exception:
        db_ok = False

    redis_ok = True
    try:
        cache.set("health_check", "ok", 5)
        redis_ok = cache.get("health_check") == "ok"
    except Exception:
        redis_ok = False

    status_val = "ok" if db_ok and redis_ok else "degraded"
    return JsonResponse({"status": status_val, "db": "ok" if db_ok else "error", "redis": "ok" if redis_ok else "error"})


urlpatterns = [
    path("", health_check, name="health"),
]
