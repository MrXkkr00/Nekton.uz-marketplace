from decimal import Decimal

import pytest

from cart.models import CartItem
from customers.models import Customer
from orders.models import Order, OrderItem
from tests.tg_helpers import TOKEN, sign_webapp


@pytest.fixture(autouse=True)
def tg(settings):
    settings.TELEGRAM_BOT_TOKEN = TOKEN


def make_order(customer=None, status="new", variant=None, name="Nekton MSA", size="40g", qty=2):
    o = Order.objects.create(customer=customer, full_name="Ali", phone="+998901234567", region="toshkent",
                             address="Chilonzor 1", subtotal_usd=Decimal("12"), total_usd=Decimal("12"), status=status)
    OrderItem.objects.create(order=o, variant=variant, product_name=name, size=size, quantity=qty, price_usd=Decimal("6"))
    return o


def login(client, tg_id=9):
    client.post("/auth/webapp/", {"init_data": sign_webapp({"id": tg_id, "first_name": "Ali"})})
    return Customer.objects.get(telegram_id=tg_id)


def test_customer_sees_only_own_orders(client, db):
    me = login(client)
    mine = make_order(me)
    other = make_order(Customer.objects.create(telegram_id=1))
    html = client.get("/orders/").content.decode()
    assert f"№{mine.number}" in html and f"№{other.number}" not in html


def test_foreign_order_detail_404(client, db):
    login(client)
    other = make_order(Customer.objects.create(telegram_id=1))
    assert client.get(f"/orders/{other.number}/").status_code == 404
    assert client.post(f"/orders/{other.number}/reorder/").status_code == 404


def test_detail_shows_items_and_address(client, db):
    me = login(client)
    o = make_order(me)
    html = client.get(f"/orders/{o.number}/").content.decode()
    assert "Nekton MSA" in html and "Chilonzor 1" in html and "Toshkent" in html


def test_guest_sees_session_orders(client, db):
    o = make_order()
    s = client.session; s["guest_order_ids"] = [o.pk]; s.save()
    assert f"№{o.number}" in client.get("/orders/").content.decode()
    assert client.get(f"/orders/{o.number}/").status_code == 200


def test_guest_empty_list(client, db):
    assert "Sizda hali buyurtma yo" in client.get("/orders/").content.decode()


def test_status_in_russian(client, db):
    me = login(client)
    make_order(me, status="shipping")
    client.cookies["django_language"] = "ru"
    assert "В пути" in client.get("/orders/").content.decode()


def test_reorder_skips_unavailable(client, product_factory):
    p = product_factory(variants=[("40g", "6"), ("80g", "10", False)])
    me = login(client)
    o = make_order(me, variant=p.variants.get(size="40g"))
    OrderItem.objects.create(order=o, variant=p.variants.get(size="80g"), product_name="Nekton MSA", size="80g",
                             quantity=1, price_usd=Decimal("10"))
    OrderItem.objects.create(order=o, variant=None, product_name="Deleted", size="1g", quantity=1, price_usd=Decimal("1"))
    r = client.post(f"/orders/{o.number}/reorder/", follow=True)
    assert r.redirect_chain[-1][0] == "/cart/"
    assert CartItem.objects.get().quantity == 2
    assert "2" in r.content.decode() and ("mavjud emas" in r.content.decode())
