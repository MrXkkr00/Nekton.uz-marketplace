import pytest
from django.core.cache import cache

from customers.models import Customer
from orders.models import Order
from tests.tg_helpers import TOKEN, sign_widget


@pytest.fixture(autouse=True)
def _setup(settings):
    settings.TELEGRAM_BOT_TOKEN = TOKEN
    settings.TELEGRAM_BOT_USERNAME = "NektonUzbekistan_bot"
    cache.clear()


def register(client, phone="90 123 45 67", pw="secret12", pw2=None, name="Ali Valiyev"):
    return client.post("/register/", {"full_name": name, "phone": phone, "password": pw, "password2": pw2 or pw})


def test_register_creates_hashed_account_and_logs_in(client, db):
    r = register(client)
    assert r.status_code == 302
    c = Customer.objects.get(phone="+998901234567")
    assert c.full_name == "Ali Valiyev" and c.telegram_id is None
    assert c.password and c.password != "secret12" and c.check_password("secret12")
    assert "Ali Valiyev" in client.get("/profile/").content.decode()


@pytest.mark.parametrize("kwargs,msg", [
    ({"pw": "123"}, "kamida 6"),
    ({"pw2": "other123"}, "bir xil emas"),
    ({"phone": "12"}, "noto&#x27;g&#x27;ri"),
    ({"name": " "}, "Ismingizni"),
])
def test_register_validation(client, db, kwargs, msg):
    r = register(client, **kwargs)
    assert r.status_code == 200 and msg in r.content.decode()
    assert not Customer.objects.exists()


def test_register_refuses_existing_password_or_telegram_account(client, db):
    register(client)
    client.post("/logout/")
    assert "akkaunt bor" in register(client).content.decode()
    Customer.objects.create(phone="+998911111111", telegram_id=5)
    assert "Telegram akkauntiga" in register(client, phone="+998911111111").content.decode()
    assert Customer.objects.count() == 2


def test_register_over_guest_record_keeps_guest_orders_private(client, db):
    guest = Customer.objects.create(phone="+998901234567", full_name="Mehmon")
    Order.objects.create(customer=guest, full_name="Mehmon", phone="+998901234567", region="toshkent_sh",
                         address="x", subtotal_usd=1, total_usd=1)
    assert register(client).status_code == 302
    guest.refresh_from_db()
    assert guest.phone is None and guest.orders.count() == 1
    me = Customer.objects.get(phone="+998901234567")
    assert me.pk != guest.pk and not me.orders.exists()


def test_password_login_and_logout(client, db):
    register(client)
    client.post("/logout/")
    r = client.post("/login/password/", {"phone": "+998 90 123-45-67", "password": "secret12", "next": "/orders/"})
    assert r.status_code == 302 and r["Location"] == "/orders/"
    assert "Ali Valiyev" in client.get("/profile/").content.decode()


def test_password_login_wrong_and_rate_limited(client, db):
    register(client)
    client.post("/logout/")
    for _ in range(5):
        r = client.post("/login/password/", {"phone": "901234567", "password": "nope"})
        assert r.status_code == 200 and "parol noto" in r.content.decode()
    r = client.post("/login/password/", {"phone": "901234567", "password": "secret12"})
    assert r.status_code == 429


def test_password_login_ignores_accounts_without_password(client, db):
    Customer.objects.create(phone="+998901234567", telegram_id=9)
    r = client.post("/login/password/", {"phone": "901234567", "password": ""})
    assert r.status_code == 200 and "parol noto" in r.content.decode()


def test_password_login_rejects_offsite_next(client, db):
    register(client)
    client.post("/logout/")
    r = client.post("/login/password/", {"phone": "901234567", "password": "secret12", "next": "https://evil.com/"})
    assert r["Location"] == "/profile/"


def login_tg(client, tg_id=777):
    import re
    state = re.search(r"state=([0-9a-f]+)", client.get("/login/").content.decode()).group(1)
    data = sign_widget({"id": tg_id, "first_name": "Ali", "username": "ali_tg"})
    data["state"] = state
    return client.get("/auth/telegram/", data)


def test_telegram_user_sets_password_then_logs_in_from_browser(client, db):
    login_tg(client)
    c = Customer.objects.get(telegram_id=777)
    r = client.post("/profile/password/", {"password": "secret12", "password2": "secret12"})
    assert "telefon raqamingizni" in r.content.decode()
    client.post("/profile/", {"full_name": "Ali", "phone": "901234567", "language": "uz"})
    assert client.post("/profile/password/", {"password": "secret12", "password2": "secret12"}).status_code == 302
    client.post("/logout/")
    client.post("/login/password/", {"phone": "901234567", "password": "secret12"})
    from cart.services import SESSION_CUSTOMER_KEY
    assert client.session[SESSION_CUSTOMER_KEY] == c.pk
    assert "ali_tg" in client.get("/profile/").content.decode()


def test_change_password_requires_current(client, db):
    register(client)
    r = client.post("/profile/password/", {"current": "bad", "password": "newpass1", "password2": "newpass1"})
    assert "Joriy parol" in r.content.decode()
    client.post("/profile/password/", {"current": "secret12", "password": "newpass1", "password2": "newpass1"})
    assert Customer.objects.get().check_password("newpass1")


def test_password_account_links_telegram(client, db):
    register(client)
    login_tg(client)
    c = Customer.objects.get()
    assert c.telegram_id == 777 and c.username == "ali_tg" and c.has_password


def test_linking_does_not_steal_existing_telegram_account(client, db):
    tg = Customer.objects.create(telegram_id=777, full_name="Bot user")
    register(client)
    login_tg(client)
    assert Customer.objects.get(phone="+998901234567").telegram_id is None
    assert Customer.objects.get(pk=tg.pk).telegram_id == 777


def test_guest_checkout_with_registered_phone_not_attached(db):
    from orders.services import _customer_for_guest
    c = Customer(phone="+998901234567")
    c.set_password("secret12")
    c.save()
    assert _customer_for_guest("+998901234567", "X") is None


def test_pages_render_in_all_languages(client, db):
    for lang in ("uz", "ru", "en"):
        client.cookies["django_language"] = lang
        assert client.get("/login/").status_code == 200
        assert client.get("/register/").status_code == 200
