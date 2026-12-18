"""Sending Broadcasts in small time-boxed batches (cPanel cron + admin action), resumable by customer id cursor."""
import logging
import time

from django.db.models import Q
from django.utils import timezone

from customers.models import Customer
from . import api
from .models import Broadcast

log = logging.getLogger(__name__)
PAUSE = 0.05  # ~20 messages/second, below Telegram's 30/s limit


def recipients(b: Broadcast):
    qs = Customer.objects.filter(telegram_id__isnull=False, bot_blocked=False)
    if b.audience != Broadcast.Audience.ALL:
        qs = qs.filter(language=b.audience)
    return qs.order_by("pk")


def _markup(b: Broadcast) -> dict | None:
    if not b.button_text.strip():
        return None
    path = (b.button_path or "/").strip()
    if path.startswith("https://"):
        button = {"text": b.button_text, "url": path}
    else:
        button = api.shop_button(b.button_text, path if path.startswith("/") else "/" + path)
    return {"inline_keyboard": [[button]]}


def send_one(b: Broadcast, chat_id) -> None:
    markup = _markup(b)
    if b.image:
        payload = {"chat_id": chat_id, "caption": b.text, "parse_mode": "HTML"}
        if markup:
            payload["reply_markup"] = markup
        if b.photo_file_id:
            api.call("sendPhoto", {**payload, "photo": b.photo_file_id})
            return
        import json

        if markup:
            payload["reply_markup"] = json.dumps(markup)
        with b.image.open("rb") as fh:
            result = api.call("sendPhoto", payload, files={"photo": (b.image.name.rsplit("/", 1)[-1], fh)},
                              timeout=(5, 30))
        sizes = (result or {}).get("photo") or []
        if sizes:
            b.photo_file_id = sizes[-1]["file_id"]
            Broadcast.objects.filter(pk=b.pk).update(photo_file_id=b.photo_file_id)
    else:
        api.send_message(chat_id, b.text, reply_markup=markup)


def process(b: Broadcast, budget_seconds: float = 50) -> Broadcast:
    """Send to the next recipients until the time budget runs out. Safe to call repeatedly."""
    deadline = time.monotonic() + budget_seconds
    if b.status == Broadcast.Status.QUEUED:
        b.status = Broadcast.Status.SENDING
        b.started_at = b.started_at or timezone.now()
        b.save(update_fields=["status", "started_at"])
    if b.status != Broadcast.Status.SENDING:
        return b
    for customer in recipients(b).filter(pk__gt=b.last_customer_id).iterator():
        if time.monotonic() > deadline:
            return b
        try:
            send_one(b, customer.telegram_id)
            b.sent_count += 1
        except api.TelegramError as e:
            if e.retry_after:
                time.sleep(min(e.retry_after, 30))
                return b  # retry this customer on the next run
            if e.blocked:
                Customer.objects.filter(pk=customer.pk).update(bot_blocked=True)
            else:
                log.warning("Broadcast %s to customer %s failed: %s", b.pk, customer.pk, e)
            b.failed_count += 1
        except Exception:
            log.exception("Broadcast %s to customer %s failed", b.pk, customer.pk)
            b.failed_count += 1
        b.last_customer_id = customer.pk
        Broadcast.objects.filter(pk=b.pk).update(
            sent_count=b.sent_count, failed_count=b.failed_count, last_customer_id=b.last_customer_id,
        )
        time.sleep(PAUSE)
    b.status = Broadcast.Status.DONE
    b.finished_at = timezone.now()
    b.save(update_fields=["status", "finished_at"])
    return b


def process_pending(budget_seconds: float = 50) -> int:
    deadline = time.monotonic() + budget_seconds
    done = 0
    for b in Broadcast.objects.filter(Q(status=Broadcast.Status.QUEUED) | Q(status=Broadcast.Status.SENDING)).order_by("pk"):
        left = deadline - time.monotonic()
        if left <= 1:
            break
        process(b, left)
        done += 1
    return done
