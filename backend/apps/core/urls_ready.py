from django.http import JsonResponse
from django.urls import path
from django.conf import settings


def ready_check(request):
    storage_ok = settings.STORAGE_PATH.exists()
    try:
        test = settings.STORAGE_PATH / ".ready_test"
        test.write_text("ok")
        test.unlink()
        writable = True
    except Exception:
        writable = False
    return JsonResponse({"status": "ok" if storage_ok and writable else "error", "storage": storage_ok, "writable": writable})


urlpatterns = [path("", ready_check)]
