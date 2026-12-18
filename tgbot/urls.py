from django.urls import path

from . import views

app_name = "tgbot"
urlpatterns = [
    path("tg/webhook/<str:secret>/", views.webhook, name="webhook"),
]
