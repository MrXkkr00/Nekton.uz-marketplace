from decimal import Decimal

import pytest
import requests
from django.urls import reverse

from cart.models import CartItem
from customers.models import Customer
from orders.models import Order, PromoCode
from tests.tg_helpers import TOKEN, sign_webapp

URL = "/checkout/"
DATA = {"full_name": "Ali Valiyev", "phone": "90 123 45 67", "region": "toshkent",
        "address": "Chilonzor 5-kvartal, 12-uy", "comment": "Kechqurun"}


@pytest.fixture(autouse=True)
def tg(settings, requests_mock):
    settings.TELEGRAM_BOT_TOKEN = TOKEN
    settings.TELEGRAM_GROUP_ID = "-100123"
    requests_mock.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json={"ok": True})
    requests_mock.post(f"https://api.telegram.org/bot{TOKEN}/sendLocation", json={"ok": True})
    return requests_mock


@pytest.fixture
def msa(product_factory):
    return product_factory(name="Nekton MSA", variants=[("40g", "6"), ("400g", "29")])


@pytest.fixture
def cart_with_items(client, msa):
    client.post("/cart/add/", {"variant_id": msa.variants.get(size="400g").pk, "quantity": 1})
    client.post("/cart/add/", {"variant_id": msa.variants.get(size="40g").pk, "quantity": 1})
    return client


@pytest.fixture
def promo10(db):
    return PromoCode.objects.create(code="NEKTONUZBEKISTAN10", percent=10)


def place(client, **extra):
    from django.test.utils import CaptureQueriesContext  # noqa
    return client.post(URL, {**DATA, **extra})


def test_checkout_page_shows_summary(cart_with_items):
    html = cart_with_items.get(URL).content.decode()
    assert "35 $" in html and "Andijon" in html and 'name="address"' in html


def test_empty_cart_redirects(client, db):
    r = client.get(URL)
    assert r.status_code == 302 and r.url == reverse("cart:detail")


def test_order_created(cart_with_items, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        r = place(cart_with_items)
    order = Order.objects.get()
    assert r.status_code == 302 and r.url == f"/orders/{order.number}/done/"
    assert order.phone == "+998901234567" and order.region == "toshkent" and order.source == "site"
    assert order.subtotal_usd == Decimal("35") and order.total_usd == Decimal("35.00")
    assert order.items.count() == 2 and order.telegram_notified
    assert Customer.objects.get(phone="+998901234567").orders.get() == order


def test_order_uses_current_db_price(cart_with_items, msa):
    msa.variants.filter(size="400g").update(price_usd=Decimal("30"))
    place(cart_with_items)
    o = Order.objects.get()
    assert o.subtotal_usd == Decimal("36") and o.items.get(size="400g").price_usd == Decimal("30")


def test_promo_applied_and_counted(cart_with_items, promo10):
    place(cart_with_items, promo_code=" nektonuzbekistan10 ")
    o = Order.objects.get()
    assert o.total_usd == Decimal("31.50") and o.discount_percent == 10 and o.promo_code == "NEKTONUZBEKISTAN10"
    promo10.refresh_from_db()
    assert promo10.used_count == 1


def test_invalid_promo_blocks_order(cart_with_items, promo10):
    r = place(cart_with_items, promo_code="NEKTON")
    assert r.status_code == 200 and Order.objects.count() == 0
    assert "Promokod topilmadi" in r.content.decode()


def test_promo_preview_endpoint(cart_with_items, promo10):
    html = cart_with_items.post("/checkout/promo/", {"promo_code": "nektonuzbekistan10"}).content.decode()
    assert "10 %" in html and "31.50 $" in html
    html = cart_with_items.post("/checkout/promo/", {"promo_code": "xxx"}).content.decode()
    assert "Promokod topilmadi" in html


def test_unavailable_item_blocks_order_without_500(cart_with_items, msa):
    msa.variants.filter(size="40g").update(is_available=False)
    r = place(cart_with_items)
    assert r.status_code == 200 and Order.objects.count() == 0
    assert "Mavjud emas" in r.content.decode() or "mavjud emas" in r.content.decode()


@pytest.mark.parametrize("field,value", [("phone", "123"), ("region", "moscow"), ("address", "ab"), ("full_name", "")])
def test_invalid_fields(cart_with_items, field, value):
    r = place(cart_with_items, **{field: value})
    assert r.status_code == 200 and Order.objects.count() == 0


def test_lat_without_lon_rejected(cart_with_items):
    r = place(cart_with_items, lat="41.3", lon="")
    assert Order.objects.count() == 0


def test_double_submit_creates_one_order(cart_with_items):
    place(cart_with_items)
    r = place(cart_with_items)
    assert Order.objects.count() == 1 and r.status_code == 302 and r.url == reverse("cart:detail")


def test_cart_cleared_after_order(cart_with_items):
    place(cart_with_items)
    assert CartItem.objects.count() == 0


def test_guest_sees_success_and_order_in_session(cart_with_items):
    r = place(cart_with_items)
    o = Order.objects.get()
    html = cart_with_items.get(r.url).content.decode()
    assert o.number in html and "operatorlarimiz" in html
    assert o.pk in cart_with_items.session["guest_order_ids"]


def test_success_page_of_other_order_404(client, cart_with_items):
    place(cart_with_items)
    from django.test import Client
    assert Client().get(f"/orders/{Order.objects.get().number}/done/").status_code == 404


def test_guest_order_not_linked_to_telegram_customer(cart_with_items):
    tg = Customer.objects.create(telegram_id=5, phone="+998901234567")
    place(cart_with_items)
    assert Order.objects.get().customer is None and tg.orders.count() == 0


def test_telegram_source_and_logged_in_customer(cart_with_items):
    cart_with_items.post("/auth/webapp/", {"init_data": sign_webapp({"id": 9, "first_name": "Ali"})})
    place(cart_with_items)
    o = Order.objects.get()
    assert o.source == "telegram" and o.customer.telegram_id == 9
    assert o.customer.phone == "+998901234567"


def test_telegram_failure_keeps_order(cart_with_items, tg, django_capture_on_commit_callbacks):
    tg.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", exc=requests.ConnectionError)
    with django_capture_on_commit_callbacks(execute=True):
        r = place(cart_with_items)
    o = Order.objects.get()
    assert r.status_code == 302 and o.telegram_notified is False
