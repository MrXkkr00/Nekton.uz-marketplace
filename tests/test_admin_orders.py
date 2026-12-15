import io
from decimal import Decimal

import openpyxl
import pytest
from django.contrib.admin import helpers
from django.urls import reverse

from customers.models import Customer
from orders.exports import orders_xlsx
from orders.models import Order, OrderItem
from tests.tg_helpers import TOKEN


def make_order(customer=None, total="12", status="new", region="toshkent", lat=None, lon=None):
    o = Order.objects.create(customer=customer, full_name="Ali", phone="+998901234567", region=region,
                             address="Chilonzor", subtotal_usd=Decimal(total), total_usd=Decimal(total),
                             status=status, lat=lat, lon=lon)
    OrderItem.objects.create(order=o, product_name="Nekton MSA", size="40g", quantity=2, price_usd=Decimal(total) / 2)
    return o


def test_order_admin_pages(admin_client, db):
    o = make_order(lat=Decimal("41.3"), lon=Decimal("69.2"))
    assert admin_client.get(reverse("admin:orders_order_changelist")).status_code == 200
    html = admin_client.get(reverse("admin:orders_order_change", args=[o.pk])).content.decode()
    assert "Nekton MSA" in html and "41.3" in html and "maps" in html


def test_order_filters_and_search(admin_client, db):
    make_order(region="andijon")
    url = reverse("admin:orders_order_changelist")
    assert admin_client.get(url, {"status": "new", "region": "andijon", "q": "+99890"}).status_code == 200


def test_status_change_from_list(admin_client, db):
    o = make_order()
    url = reverse("admin:orders_order_changelist")
    data = {"form-TOTAL_FORMS": "1", "form-INITIAL_FORMS": "1", "form-0-id": o.pk, "form-0-status": "confirmed",
            "_save": "Save"}
    admin_client.post(url, data)
    o.refresh_from_db()
    assert o.status == "confirmed"


def test_resend_to_telegram(admin_client, db, settings, requests_mock):
    settings.TELEGRAM_BOT_TOKEN = TOKEN
    settings.TELEGRAM_GROUP_ID = "-100"
    requests_mock.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json={"ok": True})
    o = make_order()
    admin_client.post(reverse("admin:orders_order_changelist"),
                      {"action": "resend_to_telegram", helpers.ACTION_CHECKBOX_NAME: [o.pk]})
    o.refresh_from_db()
    assert o.telegram_notified


def test_orders_xlsx(db):
    make_order(); make_order(total="20")
    ws = openpyxl.load_workbook(io.BytesIO(orders_xlsx(Order.objects.all()))).active
    rows = list(ws.iter_rows(values_only=True))
    assert len(rows) == 3 and "Raqam" in rows[0]


def test_export_actions(admin_client, db):
    c = Customer.objects.create(phone="+998901112233", full_name="Vali")
    o = make_order(c)
    r = admin_client.post(reverse("admin:orders_order_changelist"),
                          {"action": "export_orders_xlsx", helpers.ACTION_CHECKBOX_NAME: [o.pk]})
    assert r["Content-Type"].startswith("application/vnd.openxmlformats")
    r = admin_client.post(reverse("admin:customers_customer_changelist"),
                          {"action": "export_customers_xlsx", helpers.ACTION_CHECKBOX_NAME: [c.pk]})
    assert r["Content-Type"].startswith("application/vnd.openxmlformats")


def test_customer_admin_shows_order_stats(admin_client, db):
    c = Customer.objects.create(phone="+998901112233", full_name="Vali")
    make_order(c, total="10"); make_order(c, total="15")
    html = admin_client.get(reverse("admin:customers_customer_changelist")).content.decode()
    assert "Vali" in html and ">2<" in html and "25" in html
    html = admin_client.get(reverse("admin:customers_customer_change", args=[c.pk])).content.decode()
    assert "№" in html


def test_stats_page_access(admin_client, client, db, django_user_model):
    assert admin_client.get("/admin/stats/").status_code == 200
    assert client.get("/admin/stats/").status_code == 302
