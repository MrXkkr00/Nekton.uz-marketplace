from django.core.management.base import BaseCommand
from django.db.models import Q

from customers.models import Customer
from customers.telegram_names import fill_names_from_telegram


class Command(BaseCommand):
    help = "Bo'sh ismli bot obunachilarining ism va username'ini Telegram'dan olib to'ldiradi."

    def handle(self, **opts):
        qs = Customer.objects.filter(telegram_id__isnull=False).filter(Q(full_name="") | Q(username=""))
        self.stdout.write(f"Tekshiriladi: {qs.count()} ta mijoz...")
        r = fill_names_from_telegram(qs.iterator())
        self.stdout.write(f"Yangilandi: {r['updated']}, o'zgarmadi: {r['unchanged']}, Telegram bermadi: {r['failed']}")
