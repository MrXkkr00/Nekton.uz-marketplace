from decimal import Decimal

import pytest

from orders.models import Order, OrderItem
from orders.telegram import format_order_message, notify_new_order
from tests.tg_helpers import TOKEN


@pytest.fixture
def order(db):
    o = Order.objects.create(full_name="Ali <b>", phone="+998901234567", region="toshkent", address="Chilonzor",
                             promo_code="NEKTONUZBEKISTAN10", discount_percent=10,
                             subtotal_usd=Decimal("38"), total_usd=Decimal("34.20"), comment="Tez")
    OrderItem.objects.create(order=o, product_name="Nekton MSA", size="500g", quantity=2, price_usd=Decimal("19"))
    return o


def test_message_format(order):
    text = format_order_message(order)
    assert f"№{order.number}" in text
    assert "🛍Nekton MSA   500g" in text and "Maxsulot soni: 2" in text and "💵Narxi: 38 $" in text
    assert "Chegirma: 10 %" in text and "34.20 $" in text
    assert "📍Adress : </b> Toshkent, Chilonzor" in text
    assert "Ali &lt;b&gt;" in text  # user input escaped for HTML parse mode


def test_location_sent_when_coords(order, requests_mock, settings):
    settings.TELEGRAM_BOT_TOKEN = TOKEN
    settings.TELEGRAM_GROUP_ID = "-100"
    order.lat, order.lon = Decimal("41.311081"), Decimal("69.240562")
    order.save()
    m1 = requests_mock.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json={"ok": True})
    m2 = requests_mock.post(f"https://api.telegram.org/bot{TOKEN}/sendLocation", json={"ok": True})
    assert notify_new_order(order.id) is True
    assert m1.last_request.json()["chat_id"] == "-100" and m1.last_request.json()["parse_mode"] == "HTML"
    assert m2.called and m2.last_request.json()["latitude"] == 41.311081
    order.refresh_from_db()
    assert order.telegram_notified


def test_group_from_site_settings(order, requests_mock, settings):
    from pages.models import SiteSettings
    settings.TELEGRAM_BOT_TOKEN = TOKEN
    settings.TELEGRAM_GROUP_ID = "-100"
    s = SiteSettings.load(); s.telegram_group_id = "-200"; s.save()
    m = requests_mock.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json={"ok": True})
    notify_new_order(order.id)
    assert m.last_request.json()["chat_id"] == "-200"


def test_api_error_returns_false(order, requests_mock, settings):
    settings.TELEGRAM_BOT_TOKEN = TOKEN
    settings.TELEGRAM_GROUP_ID = "-100"
    requests_mock.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", status_code=400, json={"ok": False})
    assert notify_new_order(order.id) is False
    order.refresh_from_db()
    assert not order.telegram_notified


def test_no_token_returns_false(order, settings):
    settings.TELEGRAM_BOT_TOKEN = ""
    assert notify_new_order(order.id) is False
