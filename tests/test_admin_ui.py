import pytest
from django.urls import reverse

from customers.models import Customer
from orders.models import Order


@pytest.fixture
def order(db):
    return Order.objects.create(full_name="Ali", phone="+998901234567", region="toshkent_sh", address="x",
                                subtotal_usd=10, total_usd=10)


def test_dashboard_renders_kpis_and_latest_orders(admin_client, order):
    html = admin_client.get(reverse("admin:index")).content.decode()
    assert "Bugungi buyurtmalar" in html and "Tezkor amallar" in html
    assert order.number in html
    assert "shopping_cart" in html  # sidebar icons


def test_customer_list_shows_subscribers_with_fallback_name(admin_client, db):
    Customer.objects.create(telegram_id=123456, bot_started=True)
    Customer.objects.create(full_name="Vali", phone="+998911111111")
    html = admin_client.get(reverse("admin:customers_customer_changelist")).content.decode()
    assert "Telegram #123456" in html and "Vali" in html
    r = admin_client.get(reverse("admin:customers_customer_changelist") + "?data=full")
    assert "Telegram #123456" not in r.content.decode()


def test_customer_change_page(admin_client, db):
    c = Customer.objects.create(telegram_id=5, username="ali")
    assert admin_client.get(reverse("admin:customers_customer_change", args=[c.pk])).status_code == 200


def test_order_list_and_stats_render(admin_client, order):
    assert admin_client.get(reverse("admin:orders_order_changelist")).status_code == 200
    assert admin_client.get(reverse("admin_stats")).status_code == 200


def test_fill_names_from_telegram(db, settings, requests_mock):
    from customers.telegram_names import fill_names_from_telegram
    settings.TELEGRAM_BOT_TOKEN = "T"
    a = Customer.objects.create(telegram_id=1)
    b = Customer.objects.create(telegram_id=2)
    requests_mock.post("https://api.telegram.org/botT/getChat", [
        {"json": {"ok": True, "result": {"id": 1, "first_name": "Ali", "last_name": "V", "username": "aliv"}}},
        {"status_code": 403, "json": {"ok": False, "error_code": 403, "description": "Forbidden: bot was blocked by the user"}},
    ])
    r = fill_names_from_telegram([a, b], pause=0)
    assert r == {"updated": 1, "unchanged": 0, "failed": 1}
    a.refresh_from_db(); b.refresh_from_db()
    assert a.full_name == "Ali V" and a.username == "aliv" and b.bot_blocked
