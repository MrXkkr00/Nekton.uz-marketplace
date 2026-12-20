from django.urls import path

from . import views

app_name = "customers"
urlpatterns = [
    path("login/", views.login_page, name="login"),
    path("login/password/", views.password_login, name="password_login"),
    path("register/", views.register, name="register"),
    path("auth/telegram/", views.telegram_widget_callback, name="tg_widget"),
    path("auth/webapp/", views.telegram_webapp_auth, name="tg_webapp"),
    path("logout/", views.logout_view, name="logout"),
    path("profile/", views.profile, name="profile"),
    path("profile/password/", views.profile_password, name="profile_password"),
]
