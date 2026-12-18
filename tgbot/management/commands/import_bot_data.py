import hashlib
import re
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

import openpyxl
from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from customers.models import Customer
from customers.phone import normalize_phone
from orders.models import Order, OrderItem

ITEM_RE = re.compile(r"🛍\s*(?P<name>.+?)\s{2,}(?P<size>\S+)\s*\n\s*(?:Maxsulot soni|Номер продукта|Количество):\s*(?P<qty>\d+)"
                     r"\s*\n\s*💵(?:Narxi|Цена):\s*(?P<sum>[\d.,]+)")
DISCOUNT_RE = re.compile(r"(?:Chegirma|Скидка):\s*(\d+)\s*%")
NAME_PREFIX_RE = re.compile(r"^\d+(\.\d+)*\s+")


def _dec(value) -> Decimal:
    try:
        return Decimal(str(value).replace(",", ".")).quantize(Decimal("0.01"))
    except (InvalidOperation, TypeError):
        return Decimal("0")


class Command(BaseCommand):
    help = ("One-time import of the old Telegram bot's data into the site database: promo codes, clients, "
            "bot subscribers (reklama.txt), old orders (Zakazlar.xlsx), optionally the bot's PostgreSQL users. "
            "Safe to run again: nothing is duplicated.")

    def add_arguments(self, parser):
        parser.add_argument("--dir", default=str(Path(settings.BASE_DIR) / "bot_data"),
                            help="Folder with promacod.xlsx, Clients.xlsx, Zakazlar.xlsx, reklama.txt")
        parser.add_argument("--db-url", default="", help="Old bot DB, e.g. postgresql://user:pass@localhost/db")

    def handle(self, dir, db_url, **opts):
        folder = Path(dir)
        if not folder.is_dir():
            self.stdout.write(self.style.WARNING(f"{folder} papkasi topilmadi — import o'tkazib yuborildi"))
            return
        promo, clients = folder / "promacod.xlsx", folder / "Clients.xlsx"
        if promo.exists() and clients.exists():
            call_command("import_promos_clients", str(promo), str(clients), stdout=self.stdout)
        self.import_subscribers(folder / "reklama.txt")
        self.import_orders(folder / "Zakazlar.xlsx")
        if db_url:
            try:
                call_command("import_bot_users", db_url=db_url, stdout=self.stdout)
            except Exception as e:  # the old DB may already be gone
                self.stdout.write(self.style.WARNING(f"Bot bazasidan import bo'lmadi: {e}"))

    def import_subscribers(self, path: Path):
        if not path.exists():
            return
        created = 0
        for line in path.read_text(encoding="utf-8", errors="ignore").split():
            if not line.strip().lstrip("-").isdigit():
                continue
            tg_id = int(line)
            if tg_id <= 0:
                continue
            _, was_created = Customer.objects.get_or_create(telegram_id=tg_id, defaults={"bot_started": True})
            created += was_created
        Customer.objects.filter(telegram_id__isnull=False, bot_started=False).update(bot_started=True)
        self.stdout.write(f"bot_subscribers_new={created}")

    @transaction.atomic
    def import_orders(self, path: Path):
        if not path.exists():
            return
        created = 0
        for row in openpyxl.load_workbook(path, data_only=True).active.iter_rows(min_row=2, values_only=True):
            row = tuple(row) + (None,) * 6
            text, total, when, name, username, raw_phone = row[:6]
            if not text:
                continue
            key = "bot-archive:" + hashlib.sha1(f"{text}|{when}|{raw_phone}".encode()).hexdigest()[:16]
            if Order.objects.filter(admin_note__startswith=key).exists():
                continue
            items = []
            for m in ITEM_RE.finditer(str(text)):
                qty = int(m["qty"]) or 1
                items.append((NAME_PREFIX_RE.sub("", m["name"].strip()), m["size"], qty, _dec(m["sum"]) / qty))
            subtotal = sum((price * qty for _, _, qty, price in items), Decimal("0"))
            d = DISCOUNT_RE.search(str(text))
            try:
                phone = normalize_phone(str(raw_phone or ""))
            except ValueError:
                phone = str(raw_phone or "")[:20]
            customer = Customer.objects.filter(phone=phone).first() if phone else None
            uname = str(username or "").lstrip("@")
            if customer is None and uname and uname != "None":
                customer = Customer.objects.filter(username__iexact=uname).first()
            order = Order.objects.create(
                customer=customer, full_name=str(name or "—")[:150], phone=phone or "—", region="",
                address="Eski Telegram bot buyurtmasi", subtotal_usd=subtotal or _dec(total), total_usd=_dec(total),
                discount_percent=int(d.group(1)) if d else 0, status=Order.Status.DELIVERED,
                source=Order.Source.TELEGRAM, telegram_notified=True,
                admin_note=f"{key}\nEski botdan ko'chirildi. Username: @{uname or '—'}",
            )
            OrderItem.objects.bulk_create([
                OrderItem(order=order, product_name=n, size=s, quantity=q, price_usd=p) for n, s, q, p in items
            ])
            try:
                dt = timezone.make_aware(datetime.strptime(" ".join(str(when).split()), "%d/%m/%Y %H:%M"))
                Order.objects.filter(pk=order.pk).update(created_at=dt)
            except (ValueError, TypeError):
                pass
            created += 1
        self.stdout.write(f"old_orders_imported={created}")
