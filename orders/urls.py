from django.urls import path

from . import views

app_name = "orders"
urlpatterns = [
    path("checkout/", views.checkout, name="checkout"),
    path("checkout/promo/", views.promo_preview, name="promo"),
    path("orders/<str:number>/done/", views.success, name="success"),
]
