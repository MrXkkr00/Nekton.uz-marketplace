from django.core.management.base import BaseCommand

from orders.models import Order
from orders.telegram import notify_new_order


class Command(BaseCommand):
    help = "Send orders that never reached the Telegram group (run from cPanel cron every 5 minutes)."

    def handle(self, **opts):
        pending = Order.objects.filter(telegram_notified=False).exclude(status=Order.Status.CANCELLED)
        sent = sum(1 for pk in pending.values_list("pk", flat=True) if notify_new_order(pk))
        self.stdout.write(f"sent={sent} pending={pending.count()}")
