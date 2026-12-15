import openpyxl
from django.core.management.base import BaseCommand

from customers.models import Customer
from customers.phone import normalize_phone
from orders.models import PromoCode


class Command(BaseCommand):
    help = "Import promacod.xlsx (A code, B percent) and Clients.xlsx (B name, C username, D phone)"

    def add_arguments(self, parser):
        parser.add_argument("promo_file")
        parser.add_argument("clients_file")

    def handle(self, promo_file, clients_file, **opts):
        promos = 0
        for row in openpyxl.load_workbook(promo_file, data_only=True).active.iter_rows(min_row=2, values_only=True):
            code, percent = (row + (None, None))[:2]
            if not code or percent in (None, ""):
                continue
            PromoCode.objects.update_or_create(code=str(code).strip().upper(), defaults={"percent": int(percent)})
            promos += 1

        clients = skipped = 0
        for row in openpyxl.load_workbook(clients_file, data_only=True).active.iter_rows(min_row=2, values_only=True):
            row = tuple(row) + (None,) * 5
            name, username, raw_phone = row[1], row[2], row[3]
            try:
                phone = normalize_phone(str(raw_phone or ""))
            except ValueError:
                skipped += 1
                continue
            customer, _ = Customer.objects.get_or_create(phone=phone)
            if not customer.full_name and name:
                customer.full_name = str(name).strip()
            if not customer.username and username:
                customer.username = str(username).strip().lstrip("@")
            customer.save()
            clients += 1
        self.stdout.write(f"promocodes={promos} clients={clients} skipped={skipped}")
