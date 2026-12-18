import json
from decimal import Decimal

import openpyxl
import pytest
from django.core.management import call_command

from customers.models import Customer
from orders.models import Order, OrderItem
from tests.tg_helpers import TOKEN
from tgbot.api import webhook_secret
from tgbot.models import Broadcast

API = f"https://api.telegram.org/bot{TOKEN}"


@pytest.fixture
def tg(settings, requests_mock):
    settings.TELEGRAM_BOT_TOKEN = TOKEN
    settings.TELEGRAM_GROUP_ID = "-100"
    settings.SITE_URL = "https://nekton.uz"
    mocks = {m: requests_mock.post(f"{API}/{m}", json={"ok": True, "result": {}})
             for m in ("sendMessage", "sendPhoto", "answerCallbackQuery", "editMessageText", "sendLocation")}
    return mocks


def post_update(client, update, secret=None, header=None):
    secret = secret or webhook_secret()
    return client.post(f"/tg/webhook/{secret}/", data=json.dumps(update), content_type="application/json",
                       HTTP_X_TELEGRAM_BOT_API_SECRET_TOKEN=header if header is not None else secret)


def private_msg(text, uid=555, **user):
    return {"update_id": 1, "message": {"message_id": 1, "chat": {"id": uid, "type": "private"},
                                        "from": {"id": uid, "first_name": "Ali", "username": "ali", **user},
                                        "text": text}}


@pytest.mark.django_db
def test_webhook_rejects_wrong_secret(client, tg):
    assert post_update(client, private_msg("/start"), header="wrong").status_code == 403
    assert post_update(client, private_msg("/start"), secret="x" * 48).status_code == 403
    assert not Customer.objects.exists()


@pytest.mark.django_db
def test_start_creates_customer_and_opens_mini_app(client, tg, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        assert post_update(client, private_msg("/start", language_code="ru")).status_code == 200
    c = Customer.objects.get(telegram_id=555)
    assert c.bot_started and c.language == "ru" and c.username == "ali"
    bodies = [r.json() for r in tg["sendMessage"].request_history]
    welcome = next(b for b in bodies if b["chat_id"] == 555)
    assert welcome["reply_markup"]["inline_keyboard"][0][0]["web_app"]["url"] == "https://nekton.uz/"
    assert any(b["chat_id"] == "-100" and "Yangi mijoz" in b["text"] for b in bodies)  # group notified


@pytest.mark.django_db
def test_orders_command_lists_orders(client, tg):
    c = Customer.objects.create(telegram_id=555, full_name="Ali")
    Order.objects.create(customer=c, full_name="Ali", phone="+998901234567", region="toshkent", address="x",
                         subtotal_usd=Decimal("19"), total_usd=Decimal("19"), status="shipping")
    post_update(client, private_msg("/orders"))
    text = tg["sendMessage"].last_request.json()["text"]
    assert "19 $" in text and "Yo'lda" in text


@pytest.mark.django_db
def test_free_text_points_to_shop(client, tg):
    post_update(client, private_msg("salom"))
    assert "web_app" in json.dumps(tg["sendMessage"].last_request.json()["reply_markup"])


@pytest.mark.django_db
def test_language_callback(client, tg):
    Customer.objects.create(telegram_id=555)
    upd = {"update_id": 2, "callback_query": {"id": "q", "data": "lang:en", "from": {"id": 555, "first_name": "A"},
                                              "message": {"message_id": 9, "chat": {"id": 555, "type": "private"}}}}
    post_update(client, upd)
    assert Customer.objects.get(telegram_id=555).language == "en"
    assert tg["answerCallbackQuery"].called and tg["editMessageText"].called


@pytest.mark.django_db
def test_block_and_unblock(client, tg):
    Customer.objects.create(telegram_id=555, bot_started=True)
    upd = {"update_id": 3, "my_chat_member": {"chat": {"id": 555, "type": "private"},
                                              "new_chat_member": {"status": "kicked"}}}
    post_update(client, upd)
    assert Customer.objects.get(telegram_id=555).bot_blocked
    upd["my_chat_member"]["new_chat_member"]["status"] = "member"
    post_update(client, upd)
    assert not Customer.objects.get(telegram_id=555).bot_blocked


@pytest.mark.django_db
def test_group_id_command(client, tg):
    upd = {"update_id": 4, "message": {"message_id": 1, "chat": {"id": -1009, "type": "supergroup"},
                                       "from": {"id": 1, "first_name": "A"}, "text": "/id@NektorBot"}}
    post_update(client, upd)
    assert "-1009" in tg["sendMessage"].last_request.json()["text"]
    assert not Customer.objects.exists()


@pytest.mark.django_db
def test_status_change_notifies_customer(tg, django_capture_on_commit_callbacks):
    c = Customer.objects.create(telegram_id=777, language="uz")
    o = Order.objects.create(customer=c, full_name="A", phone="+998901234567", region="toshkent", address="x",
                             subtotal_usd=Decimal("5"), total_usd=Decimal("5"))
    with django_capture_on_commit_callbacks(execute=True):
        o.status = Order.Status.CONFIRMED
        o.save()
    body = tg["sendMessage"].last_request.json()
    assert body["chat_id"] == 777 and "Tasdiqlandi" in body["text"]


@pytest.mark.django_db
def test_blocked_customer_marked(settings, requests_mock):
    from tgbot.notify import notify_customer_status
    settings.TELEGRAM_BOT_TOKEN = TOKEN
    requests_mock.post(f"{API}/sendMessage", status_code=403,
                       json={"ok": False, "error_code": 403, "description": "Forbidden: bot was blocked by the user"})
    c = Customer.objects.create(telegram_id=777)
    o = Order.objects.create(customer=c, full_name="A", phone="1", region="", address="x",
                             subtotal_usd=Decimal("5"), total_usd=Decimal("5"))
    assert notify_customer_status(o.pk) is False
    assert Customer.objects.get(pk=c.pk).bot_blocked


@pytest.mark.django_db
def test_checkout_notifies_customer(tg, django_capture_on_commit_callbacks):
    from tgbot.notify import notify_customer_order_created
    c = Customer.objects.create(telegram_id=888, language="ru")
    o = Order.objects.create(customer=c, full_name="A", phone="1", region="toshkent", address="x",
                             subtotal_usd=Decimal("12.5"), total_usd=Decimal("12.5"))
    assert notify_customer_order_created(o.pk)
    body = tg["sendMessage"].last_request.json()
    assert body["chat_id"] == 888 and "12.50 $" in body["text"] and "принят" in body["text"]


@pytest.mark.django_db
def test_broadcast_sends_to_audience_and_finishes(tg):
    Customer.objects.create(telegram_id=1, language="uz")
    Customer.objects.create(telegram_id=2, language="ru")
    Customer.objects.create(telegram_id=3, language="uz", bot_blocked=True)
    Customer.objects.create(phone="+998901112233")  # no telegram
    b = Broadcast.objects.create(title="t", text="Aksiya!", audience="uz", status=Broadcast.Status.QUEUED)
    from tgbot.broadcast import process
    process(b, budget_seconds=10)
    b.refresh_from_db()
    assert b.status == Broadcast.Status.DONE and b.sent_count == 1
    assert [r.json()["chat_id"] for r in tg["sendMessage"].request_history] == [1]


@pytest.mark.django_db
def test_run_bot_tasks_continues_broadcast(tg):
    Customer.objects.create(telegram_id=1)
    b = Broadcast.objects.create(title="t", text="x", status=Broadcast.Status.SENDING)
    call_command("run_bot_tasks", budget=5)
    b.refresh_from_db()
    assert b.status == Broadcast.Status.DONE and b.sent_count == 1


@pytest.mark.django_db
def test_import_bot_data(tmp_path):
    wb = openpyxl.Workbook(); ws = wb.active
    ws.append(["Promacod", "Foiz"]); ws.append(["nekton10", 10]); wb.save(tmp_path / "promacod.xlsx")
    wb = openpyxl.Workbook(); ws = wb.active
    ws.append(["№", "Ism", "Username", "Nomer", "Sana"]); ws.append([1, "Vali", "vali", "+998901234567", None])
    wb.save(tmp_path / "Clients.xlsx")
    wb = openpyxl.Workbook(); ws = wb.active
    ws.append(["Buyurtma nomi", "Narxi", "vaqti", "Ism", "Username", "Telefon raqam"])
    ws.append(["🛍27.1 Nekton E   70g\nMaxsulot soni: 2\n💵Narxi: 26 $\n\n 🛍4.1 Nekton S   75g\nMaxsulot soni: 1\n"
               "💵Narxi: 12 $\n\n 💵Umumiy summa : <b>38 $</b>\n", 38, "19/04/2025  19:11", "Vali", "@vali",
               "998901234567"])
    wb.save(tmp_path / "Zakazlar.xlsx")
    (tmp_path / "reklama.txt").write_text("111\n222\n\n111\n")
    for _ in range(2):  # idempotent
        call_command("import_bot_data", dir=str(tmp_path))
    assert Customer.objects.filter(telegram_id__in=[111, 222], bot_started=True).count() == 2
    order = Order.objects.get()
    assert order.total_usd == Decimal("38") and order.status == "delivered" and order.customer.full_name == "Vali"
    assert order.created_at.year == 2025
    items = list(OrderItem.objects.order_by("id").values_list("product_name", "size", "quantity", "price_usd"))
    assert items == [("Nekton E", "70g", 2, Decimal("13")), ("Nekton S", "75g", 1, Decimal("12"))]


@pytest.mark.django_db
def test_broadcast_admin_pages(admin_client, tg):
    Customer.objects.create(telegram_id=1)
    assert admin_client.get("/admin/tgbot/broadcast/").status_code == 200
    assert admin_client.get("/admin/tgbot/broadcast/add/").status_code == 200
    b = Broadcast.objects.create(title="t", text="x")
    resp = admin_client.post("/admin/tgbot/broadcast/", {"action": "start_sending", "_selected_action": [b.pk]})
    assert resp.status_code == 302
    b.refresh_from_db()
    assert b.status == Broadcast.Status.DONE and b.sent_count == 1
    resp = admin_client.post("/admin/tgbot/broadcast/", {"action": "send_test_to_group", "_selected_action": [b.pk]})
    assert tg["sendMessage"].last_request.json()["chat_id"] == "-100"
