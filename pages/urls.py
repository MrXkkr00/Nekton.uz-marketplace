from django.urls import path

from . import views

app_name = "pages"
urlpatterns = [
    path("contact/", views.contact, name="contact"),
    path("dealers/", views.dealers, name="dealers"),
    path("about/", views.about, name="about"),
]
