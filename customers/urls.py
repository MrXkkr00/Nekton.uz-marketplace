from django.urls import path

from . import views

app_name = "customers"
urlpatterns = [
    path("login/", views.login_page, name="login"),
    path("auth/telegram/", views.telegram_widget_callback, name="tg_widget"),
    path("auth/webapp/", views.telegram_webapp_auth, name="tg_webapp"),
    path("logout/", views.logout_view, name="logout"),
    path("profile/", views.profile, name="profile"),
]
