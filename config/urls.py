from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path

from importer.admin_views import export_view, import_view


def health(request):
    return HttpResponse("ok", content_type="text/plain")


urlpatterns = [
    path("health/", health),
    path("i18n/", include("django.conf.urls.i18n")),
    path("admin/import/", import_view, name="admin_import"),
    path("admin/import/export/<str:lang>/", export_view, name="admin_export"),
    path("admin/", admin.site.urls),
    path("", include("pages.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
