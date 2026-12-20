"""Unfold admin: sidebar badges and the dashboard (admin home page) data."""
from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, Q, Sum
from django.urls import reverse
from django.utils import timezone


def new_orders_badge(request):
    from orders.models import Order

    n = Order.objects.filter(status=Order.Status.NEW).count()
    return n or None


def _money(value) -> str:
    return f"{(value or Decimal('0')):,.2f} $".replace(",", " ")


def dashboard_callback(request, context):
    from customers.models import Customer
    from orders.models import Order

    now = timezone.localtime()
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    valid = Order.objects.exclude(status=Order.Status.CANCELLED)

    def agg(qs):
        a = qs.aggregate(n=Count("id"), s=Sum("total_usd"))
        return a["n"] or 0, a["s"]

    today_n, today_sum = agg(valid.filter(created_at__gte=today))
    month_n, month_sum = agg(valid.filter(created_at__gte=now - timedelta(days=30)))
    new_n = Order.objects.filter(status=Order.Status.NEW).count()
    customers = Customer.objects.aggregate(
        total=Count("id"),
        week=Count("id", filter=Q(created_at__gte=now - timedelta(days=7))),
        bot=Count("id", filter=Q(telegram_id__isnull=False, bot_blocked=False)),
    )
    orders_url = reverse("admin:orders_order_changelist")
    kpis = [
        {"title": "Bugungi buyurtmalar", "value": today_n, "sub": _money(today_sum), "icon": "today",
         "href": orders_url},
        {"title": "Yangi (ko'rilmagan)", "value": new_n, "sub": "tasdiqlash kutilmoqda", "icon": "notifications_active",
         "href": f"{orders_url}?status__exact=new"},
        {"title": "30 kunlik savdo", "value": _money(month_sum), "sub": f"{month_n} ta buyurtma", "icon": "payments",
         "href": reverse("admin_stats")},
        {"title": "Mijozlar", "value": customers["total"], "sub": f"+{customers['week']} shu hafta · botda {customers['bot']}",
         "icon": "group", "href": reverse("admin:customers_customer_changelist")},
    ]
    latest = Order.objects.select_related("customer").order_by("-created_at")[:8]
    context.update({
        "title": "Bosh panel",
        "kpis": kpis,
        "latest_orders": latest,
        "quick_links": [
            ("add_box", "Mahsulot qo'shish", reverse("admin:catalog_product_add")),
            ("sell", "Promokod yaratish", reverse("admin:orders_promocode_add")),
            ("campaign", "Reklama yuborish", reverse("admin:tgbot_broadcast_add")),
            ("bar_chart", "Statistika", reverse("admin_stats")),
            ("settings", "Sayt sozlamalari", reverse("admin:pages_sitesettings_changelist")),
            ("open_in_new", "Saytni ochish", "/"),
        ],
    })
    return context
