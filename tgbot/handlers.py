"""Webhook update handling. The bot is intentionally tiny: the shop itself lives in the site / Mini App."""
import logging
from html import escape

from django.db import transaction

from customers.models import Customer
from . import api
from .notify import notify_group_new_customer
from .texts import status_label, t

log = logging.getLogger(__name__)
LANGS = ("uz", "ru", "en")


def _lang_from_code(code: str | None) -> str:
    code = (code or "").lower()
    if code.startswith("ru"):
        return "ru"
    if code.startswith("en"):
        return "en"
    return "uz"


def upsert_bot_customer(user: dict) -> tuple[Customer, bool]:
    tg_id = int(user["id"])
    name = " ".join(p for p in (user.get("first_name"), user.get("last_name")) if p).strip()
    customer, created = Customer.objects.get_or_create(
        telegram_id=tg_id,
        defaults={"full_name": name, "username": user.get("username") or "",
                  "language": _lang_from_code(user.get("language_code"))},
    )
    fields = []
    if user.get("username") and customer.username != user["username"]:
        customer.username = user["username"]
        fields.append("username")
    if not customer.full_name and name:
        customer.full_name = name
        fields.append("full_name")
    if not customer.bot_started or customer.bot_blocked:
        customer.bot_started, customer.bot_blocked = True, False
        fields += ["bot_started", "bot_blocked"]
    if fields:
        customer.save(update_fields=fields)
    if created:
        transaction.on_commit(lambda: notify_group_new_customer(customer.pk, "bot"))
    return customer, created


def _shop_markup(lang: str) -> dict:
    return {"inline_keyboard": [
        [api.shop_button(t("open_shop", lang))],
        [api.shop_button(t("my_orders_btn", lang), "/orders/")],
    ]}


def _lang_markup() -> dict:
    return {"inline_keyboard": [[
        {"text": "🇺🇿 O'zbekcha", "callback_data": "lang:uz"},
        {"text": "🇷🇺 Русский", "callback_data": "lang:ru"},
        {"text": "🇬🇧 English", "callback_data": "lang:en"},
    ]]}


def _orders_text(customer: Customer) -> str:
    orders = list(customer.orders.all()[:5])
    lang = customer.language
    if not orders:
        return t("no_orders", lang)
    lines = [t("orders_title", lang)]
    for o in orders:
        total = f"{o.total_usd:.2f}".rstrip("0").rstrip(".")
        lines.append(f"№{o.number} · {o.created_at:%d.%m.%Y} · {total} $ · {status_label(o.status, lang)}")
    return "\n".join(lines)


def _contact_text(lang: str) -> str:
    from pages.models import SiteSettings

    s = SiteSettings.load()
    return t("contact", lang, phone=escape(s.phone), tg=escape(s.telegram_username))


def handle_private_message(msg: dict) -> None:
    user = msg.get("from") or {}
    if not user.get("id") or user.get("is_bot"):
        return
    chat_id = msg["chat"]["id"]
    customer, created = upsert_bot_customer(user)
    lang = customer.language
    text = (msg.get("text") or "").strip()
    command = text.split()[0].split("@")[0].lower() if text.startswith("/") else ""

    if command == "/start":
        name = escape(customer.full_name or user.get("first_name") or "")
        api.send_message(chat_id, t("welcome", lang, name=name), _shop_markup(lang))
        if created:
            api.send_message(chat_id, t("choose_lang", lang), _lang_markup())
    elif command in ("/orders", "/buyurtmalar"):
        api.send_message(chat_id, _orders_text(customer), _shop_markup(lang))
    elif command in ("/contact", "/aloqa"):
        api.send_message(chat_id, _contact_text(lang))
    elif command in ("/lang", "/til"):
        api.send_message(chat_id, t("choose_lang", lang), _lang_markup())
    elif command == "/help":
        api.send_message(chat_id, t("help", lang), _shop_markup(lang))
    elif command in ("/id", "/chatid"):
        api.send_message(chat_id, f"Chat ID: <code>{chat_id}</code>", parse_mode="HTML")
    else:
        api.send_message(chat_id, t("use_shop", lang), _shop_markup(lang))


def handle_group_message(msg: dict) -> None:
    text = (msg.get("text") or "").strip()
    command = text.split()[0].split("@")[0].lower() if text.startswith("/") else ""
    if command in ("/id", "/chatid"):
        api.send_message(msg["chat"]["id"], f"Chat ID: <code>{msg['chat']['id']}</code>")


def handle_callback(cb: dict) -> None:
    data = cb.get("data") or ""
    user = cb.get("from") or {}
    if data.startswith("lang:") and data[5:] in LANGS and user.get("id"):
        lang = data[5:]
        customer, _ = upsert_bot_customer(user)
        Customer.objects.filter(pk=customer.pk).update(language=lang)
        api.call("answerCallbackQuery", {"callback_query_id": cb["id"], "text": t("lang_set", lang)})
        message = cb.get("message")
        if message:
            api.call("editMessageText", {
                "chat_id": message["chat"]["id"], "message_id": message["message_id"],
                "text": t("lang_set", lang),
            })
            api.send_message(message["chat"]["id"], t("use_shop", lang), _shop_markup(lang))
        return
    api.call("answerCallbackQuery", {"callback_query_id": cb["id"]})


def handle_my_chat_member(upd: dict) -> None:
    chat = upd.get("chat") or {}
    if chat.get("type") != "private":
        return
    status = (upd.get("new_chat_member") or {}).get("status")
    tg_id = chat.get("id")
    if status in ("kicked", "left"):
        Customer.objects.filter(telegram_id=tg_id).update(bot_blocked=True)
    elif status == "member":
        Customer.objects.filter(telegram_id=tg_id).update(bot_blocked=False, bot_started=True)


def handle_update(update: dict) -> None:
    try:
        if "message" in update:
            msg = update["message"]
            if msg.get("chat", {}).get("type") == "private":
                handle_private_message(msg)
            else:
                handle_group_message(msg)
        elif "callback_query" in update:
            handle_callback(update["callback_query"])
        elif "my_chat_member" in update:
            handle_my_chat_member(update["my_chat_member"])
    except Exception:
        # Never let Telegram retry an update forever because of one bad message.
        log.exception("Telegram update %s failed", update.get("update_id"))
