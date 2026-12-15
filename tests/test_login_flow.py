import pytest

from cart.models import Cart, CartItem
from customers.models import Customer
from tests.tg_helpers import TOKEN, sign_webapp, sign_widget

USER = {"id": 777, "first_name": "Ali", "last_name": "Valiyev", "username": "ali_v", "language_code": "ru"}


@pytest.fixture(autouse=True)
def bot_token(settings):
    settings.TELEGRAM_BOT_TOKEN = TOKEN
    settings.TELEGRAM_BOT_USERNAME = "NektorUzbekiston_bot"


def test_webapp_login_creates_customer_and_merges_cart(client, product_factory):
    p = product_factory(variants=[("40g", "6")])
    client.post("/cart/add/", {"variant_id": p.variants.get().pk, "quantity": 2})
    r = client.post("/auth/webapp/", {"init_data": sign_webapp(USER)})
    assert r.status_code == 200 and r.json() == {"ok": True}
    c = Customer.objects.get(telegram_id=777)
    assert c.full_name == "Ali Valiyev" and c.username == "ali_v" and c.language == "ru"
    assert Cart.objects.get(customer=c).items.get().quantity == 2
    assert client.session["source"] == "telegram"
    assert "Ali Valiyev" in client.get("/profile/").content.decode()


def test_webapp_login_merges_into_existing_customer_cart(client, product_factory):
    p = product_factory(variants=[("40g", "6")])
    c = Customer.objects.create(telegram_id=777, full_name="Ali")
    cart = Cart.objects.create(customer=c)
    CartItem.objects.create(cart=cart, variant=p.variants.get(), quantity=1)
    client.post("/cart/add/", {"variant_id": p.variants.get().pk, "quantity": 2})
    client.post("/auth/webapp/", {"init_data": sign_webapp(USER)})
    assert Cart.objects.count() == 1 and cart.items.get().quantity == 3
    assert Customer.objects.get().full_name == "Ali"  # existing name kept


def test_webapp_bad_data_403(client, db):
    assert client.post("/auth/webapp/", {"init_data": "hash=bad"}).status_code == 403
    assert Customer.objects.count() == 0


def test_widget_login_redirects(client, db):
    import re
    state = re.search(r"state=([0-9a-f]+)", client.get("/login/").content.decode()).group(1)
    data = sign_widget({"id": 555, "first_name": "Vali", "username": "vali"})
    data["state"] = state
    r = client.get("/auth/telegram/", data)
    assert r.status_code == 302 and Customer.objects.filter(telegram_id=555).exists()
    assert client.session.get("source") != "telegram"


def test_widget_bad_hash(client, db):
    import re
    state = re.search(r"state=([0-9a-f]+)", client.get("/login/").content.decode()).group(1)
    data = sign_widget({"id": 555, "first_name": "Vali"})
    data["state"] = state
    data["id"] = "556"
    r = client.get("/auth/telegram/", data)
    assert r.status_code == 403


def test_profile_requires_login_shows_widget(client, db):
    html = client.get("/profile/").content.decode()
    assert "telegram-widget.js" in html and 'data-telegram-login="NektorUzbekiston_bot"' in html


def test_profile_phone_normalized(client, db):
    client.post("/auth/webapp/", {"init_data": sign_webapp(USER)})
    client.post("/profile/", {"full_name": "Ali V", "phone": "90 123 45 67", "language": "uz"})
    c = Customer.objects.get(telegram_id=777)
    assert c.phone == "+998901234567" and c.full_name == "Ali V"


def test_profile_phone_of_other_telegram_customer_rejected(client, db):
    Customer.objects.create(telegram_id=1, phone="+998901234567")
    client.post("/auth/webapp/", {"init_data": sign_webapp(USER)})
    r = client.post("/profile/", {"full_name": "Ali", "phone": "+998901234567", "language": "uz"})
    assert "boshqa mijozga tegishli" in r.content.decode() or "принадлежит другому" in r.content.decode()
    assert Customer.objects.get(telegram_id=777).phone is None


def test_profile_phone_of_guest_customer_does_not_leak_orders(client, db):
    from orders.models import Order
    guest = Customer.objects.create(phone="+998901234567", full_name="Guest")
    Order.objects.create(customer=guest, full_name="G", phone="+998901234567", region="toshkent",
                         address="x", subtotal_usd=1, total_usd=1)
    client.post("/auth/webapp/", {"init_data": sign_webapp(USER)})
    client.post("/profile/", {"full_name": "Ali", "phone": "+998901234567", "language": "uz"})
    me = Customer.objects.get(telegram_id=777)
    # no SMS verification: typing someone's phone must not hand over their orders and addresses
    assert me.orders.count() == 0 and me.phone is None
    assert Customer.objects.get(pk=guest.pk).orders.count() == 1


def test_logout(client, db):
    client.post("/auth/webapp/", {"init_data": sign_webapp(USER)})
    client.post("/logout/")
    assert "customer_id" not in client.session
