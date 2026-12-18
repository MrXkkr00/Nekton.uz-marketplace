from django.core.management.base import BaseCommand

from orders.models import Order
from orders.telegram import notify_new_order
from tgbot.broadcast import process_pending


class Command(BaseCommand):
    help = "cPanel cron, every minute: resend orders that missed the group, continue broadcasts."

    def add_arguments(self, parser):
        parser.add_argument("--budget", type=float, default=50, help="Seconds to spend on broadcasts")

    def handle(self, budget, **opts):
        pending = Order.objects.filter(telegram_notified=False).exclude(status=Order.Status.CANCELLED)
        resent = sum(1 for pk in pending.values_list("pk", flat=True)[:20] if notify_new_order(pk))
        broadcasts = process_pending(budget)
        self.stdout.write(f"orders_resent={resent} broadcasts_processed={broadcasts}")
