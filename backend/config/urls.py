"""Root routes and development-only media serving."""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health_check(request):
    return JsonResponse({"status": "ok"})


# Public and staff routes are grouped in the application URL configuration.
urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(("veenails.api.urls", "api"), namespace="api")),
    path("health/", health_check, name="health-check"),
    path("", include("veenails.urls")),
]

if settings.DEBUG:
    # Expose uploaded files locally during development.
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
