from django.urls import path

from . import views

app_name = "orders"
urlpatterns = [
    path("checkout/", views.checkout, name="checkout"),
    path("checkout/promo/", views.promo_preview, name="promo"),
    path("orders/", views.order_list, name="list"),
    path("orders/<str:number>/", views.order_detail, name="detail"),
    path("orders/<str:number>/done/", views.success, name="success"),
    path("orders/<str:number>/reorder/", views.reorder, name="reorder"),
]
