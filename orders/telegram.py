import logging
from html import escape

from django.conf import settings
from django.utils import timezone

from core.regions import region_label
from .models import Order

log = logging.getLogger(__name__)


def _money(value) -> str:
    return f"{value:.0f}" if value == value.to_integral_value() else f"{value:.2f}"


def format_order_message(order: Order) -> str:
    created = timezone.localtime(order.created_at)
    username = f"@{order.customer.username}" if order.customer and order.customer.username else "—"
    lines = [
        f"<b>🆕 Buyurtma №{order.number}</b> ({order.get_source_display()})",
        f"<b>🙋🏻‍♂️Mijoz :</b> {escape(order.full_name)}",
        f"<b>📕Username :</b> {escape(username)}",
        f"<b>📲Nomer :</b>  {escape(order.phone)}",
        f"<b>⏱Vaqt :</b> {created:%H:%M %d/%m/%Y}",
        f"<b>📍Adress : </b> {escape(region_label(order.region, 'uz'))}, {escape(order.address)}",
    ]
    if order.comment:
        lines.append(f"<b>💬Izoh :</b> {escape(order.comment)}")
    lines.append("")
    for item in order.items.all():
        lines += [
            f"🛍{escape(item.product_name)}   {escape(item.size)}",
            f"Maxsulot soni: {item.quantity}",
            f"💵Narxi: {_money(item.line_total)} $",
            "",
        ]
    if order.discount_percent:
        lines.append(f"Summa: {_money(order.subtotal_usd)} $")
        lines.append(f"Promokod: {escape(order.promo_code)}")
        lines.append(f"Chegirma: {order.discount_percent} %")
    lines.append(f"💵Umumiy summa : <b>{_money(order.total_usd)} $</b>")
    return "\n".join(lines)


def _group_id() -> str:
    from tgbot.notify import group_id

    return group_id()


def _call(method: str, payload: dict) -> None:
    from tgbot.api import call

    call(method, payload, timeout=(3, 5))


def notify_new_order(order_id: int) -> bool:
    """Send the order to the Telegram group. Never raises; returns True when delivered."""
    try:
        if not settings.TELEGRAM_BOT_TOKEN:
            raise RuntimeError("TELEGRAM_BOT_TOKEN is not set")
        order = Order.objects.select_related("customer").prefetch_related("items").get(pk=order_id)
        chat_id = _group_id()
        if not chat_id:
            raise RuntimeError("Telegram group id is not set")
        reply_markup = None
        if settings.SITE_URL:
            admin_url = settings.SITE_URL.rstrip("/") + f"/admin/orders/order/{order.pk}/change/"
            reply_markup = {"inline_keyboard": [[{"text": "⚙️ Admin panelda ochish", "url": admin_url}]]}
        payload = {"chat_id": chat_id, "text": format_order_message(order), "parse_mode": "HTML"}
        if reply_markup and admin_url.startswith("https://"):
            payload["reply_markup"] = reply_markup
        _call("sendMessage", payload)
        if order.lat is not None and order.lon is not None:
            _call("sendLocation", {"chat_id": chat_id, "latitude": float(order.lat), "longitude": float(order.lon)})
        Order.objects.filter(pk=order_id).update(telegram_notified=True)
        return True
    except Exception:
        log.exception("Order %s: Telegram notification failed", order_id)
        return False
