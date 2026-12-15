import sqlite3

from django.core.management.base import BaseCommand
from django.db import transaction

from customers.models import Customer
from customers.phone import normalize_phone

QUERY = "SELECT user_id, user_name, name, phone_nomer FROM Users"


def fetch_rows(db_url: str):
    if db_url.startswith("sqlite:///"):
        con = sqlite3.connect(db_url[len("sqlite:///"):])
        try:
            return con.execute(QUERY).fetchall()
        finally:
            con.close()
    import psycopg

    with psycopg.connect(db_url) as con:
        return con.execute(QUERY.replace("Users", "users")).fetchall()


class Command(BaseCommand):
    help = "Import bot users (Users table of the bot's PostgreSQL DB) as customers, keyed by Telegram ID."

    def add_arguments(self, parser):
        parser.add_argument("--db-url", required=True, help="postgresql://user:pass@host/db or sqlite:///path")

    def handle(self, db_url, **opts):
        created = updated = 0
        with transaction.atomic():
            for tg_id, username, name, raw_phone in fetch_rows(db_url):
                try:
                    tg_id = int(tg_id)
                except (TypeError, ValueError):
                    continue
                try:
                    phone = normalize_phone(str(raw_phone or ""))
                except ValueError:
                    phone = None
                customer = Customer.objects.filter(telegram_id=tg_id).first()
                if customer is None and phone:
                    customer = Customer.objects.filter(phone=phone, telegram_id__isnull=True).first()
                if customer is None:
                    customer = Customer(telegram_id=tg_id)
                    created += 1
                else:
                    updated += 1
                customer.telegram_id = tg_id
                if phone and not customer.phone and not Customer.objects.filter(phone=phone).exclude(pk=customer.pk).exists():
                    customer.phone = phone
                customer.full_name = customer.full_name or (name or "").strip()
                if username and username != "None":
                    customer.username = username.strip().lstrip("@")
                customer.save()
        self.stdout.write(f"created={created} updated={updated}")
