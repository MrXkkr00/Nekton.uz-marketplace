"""Notifications the site sends through the bot. None of these raise: a Telegram outage never breaks the site."""
import logging
from html import escape

from customers.models import Customer
from orders.models import Order
from . import api
from .texts import status_label, t

log = logging.getLogger(__name__)


def _settings():
    from pages.models import SiteSettings

    return SiteSettings.load()


def group_id() -> str:
    from django.conf import settings

    return _settings().telegram_group_id.strip() or settings.TELEGRAM_GROUP_ID


def _fmt(value) -> str:
    return f"{value:.0f}" if value == value.to_integral_value() else f"{value:.2f}"


def send_to_customer(customer: Customer, text: str, reply_markup: dict | None = None) -> bool:
    if not customer.telegram_id or customer.bot_blocked:
        return False
    try:
        api.send_message(customer.telegram_id, text, reply_markup=reply_markup)
    except api.TelegramError as e:
        if e.blocked:
            Customer.objects.filter(pk=customer.pk).update(bot_blocked=True)
        else:
            log.warning("Telegram message to customer %s failed: %s", customer.pk, e)
        return False
    except Exception:
        log.exception("Telegram message to customer %s failed", customer.pk)
        return False
    if not customer.bot_started:
        Customer.objects.filter(pk=customer.pk).update(bot_started=True)
    return True


def _orders_button(lang: str) -> dict:
    return {"inline_keyboard": [[api.shop_button(t("my_orders_btn", lang), "/orders/")]]}


def notify_customer_order_created(order_id: int) -> bool:
    try:
        order = Order.objects.select_related("customer").get(pk=order_id)
        if not order.customer or not _settings().notify_customer_status:
            return False
        lang = order.customer.language
        text = t("order_created", lang, number=order.number, total=_fmt(order.total_usd))
        return send_to_customer(order.customer, text, _orders_button(lang))
    except Exception:
        log.exception("Order %s: customer notification failed", order_id)
        return False


def notify_customer_status(order_id: int) -> bool:
    try:
        order = Order.objects.select_related("customer").get(pk=order_id)
        if not order.customer or not _settings().notify_customer_status:
            return False
        lang = order.customer.language
        text = t("order_status", lang, number=order.number, status=status_label(order.status, lang))
        return send_to_customer(order.customer, text, _orders_button(lang))
    except Exception:
        log.exception("Order %s: status notification failed", order_id)
        return False


def notify_group_new_customer(customer_id: int, via: str) -> bool:
    try:
        if not _settings().notify_new_customers:
            return False
        chat = group_id()
        if not chat:
            return False
        c = Customer.objects.get(pk=customer_id)
        username = f"@{c.username}" if c.username else "—"
        text = (f"👤 <b>Yangi mijoz</b> ({escape(via)})\n"
                f"Ism: {escape(c.full_name or '—')}\nUsername: {escape(username)}\n"
                f"Telefon: {escape(c.phone or '—')}\nJami mijozlar: {Customer.objects.count()}")
        api.send_message(chat, text)
        return True
    except Exception:
        log.exception("New customer %s: group notification failed", customer_id)
        return False
