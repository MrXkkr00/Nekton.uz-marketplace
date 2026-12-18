from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path, re_path
from django.views.static import serve

from django.contrib.sitemaps.views import sitemap

from catalog.sitemaps import sitemaps
from orders.admin import stats_view
from importer.admin_views import export_view


def health(request):
    return HttpResponse("ok", content_type="text/plain")


urlpatterns = [
    path("health/", health),
    path("", include("tgbot.urls")),
    path("i18n/", include("django.conf.urls.i18n")),
    path("admin/stats/", stats_view, name="admin_stats"),
    path("admin/export/<str:lang>/", export_view, name="admin_export"),
    path("admin/", admin.site.urls),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
    path("", include("pages.urls")),
    path("cart/", include("cart.urls")),
    path("", include("customers.urls")),
    path("", include("orders.urls")),
    path("", include("catalog.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
elif settings.SERVE_MEDIA:
    urlpatterns.insert(0, re_path(r"^media/(?P<path>.*)$", serve, {"document_root": settings.MEDIA_ROOT}))
