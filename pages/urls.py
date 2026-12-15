from django.urls import path

from . import views

app_name = "pages"
urlpatterns = [
    path("contact/", views.contact, name="contact"),
    path("dealers/", views.dealers, name="dealers"),
    path("about/", views.about, name="about"),
    path("manifest.webmanifest", views.manifest, name="manifest"),
    path("sw.js", views.service_worker, name="sw"),
]
