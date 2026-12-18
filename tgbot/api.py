"""Thin Telegram Bot API client shared by the whole site (notifications, webhook replies, broadcasts)."""
import hashlib
import logging

import requests
from django.conf import settings

log = logging.getLogger(__name__)
API = "https://api.telegram.org/bot{token}/{method}"


class TelegramError(RuntimeError):
    def __init__(self, method: str, status: int, description: str, error_code: int | None = None, retry_after: int = 0):
        super().__init__(f"Telegram {method} failed: {status} {description[:200]}")
        self.status = status
        self.description = description
        self.error_code = error_code or status
        self.retry_after = retry_after

    @property
    def blocked(self) -> bool:
        """The user blocked the bot, deleted their account or never started it."""
        d = self.description.lower()
        return self.error_code == 403 or "chat not found" in d or "user is deactivated" in d


def call(method: str, payload: dict | None = None, files: dict | None = None, timeout=(3, 10)) -> dict:
    token = settings.TELEGRAM_BOT_TOKEN
    if not token:
        raise TelegramError(method, 0, "TELEGRAM_BOT_TOKEN is not set")
    url = API.format(token=token, method=method)
    if files:
        resp = requests.post(url, data=payload or {}, files=files, timeout=timeout)
    else:
        resp = requests.post(url, json=payload or {}, timeout=timeout)
    try:
        body = resp.json()
    except ValueError:
        body = {}
    if resp.status_code != 200 or not body.get("ok"):
        params = body.get("parameters") or {}
        raise TelegramError(method, resp.status_code, body.get("description") or resp.text,
                            body.get("error_code"), int(params.get("retry_after") or 0))
    return body.get("result")


def send_message(chat_id, text: str, reply_markup: dict | None = None, parse_mode: str | None = "HTML") -> dict:
    payload = {"chat_id": chat_id, "text": text, "disable_web_page_preview": True}
    if parse_mode:
        payload["parse_mode"] = parse_mode
    if reply_markup:
        payload["reply_markup"] = reply_markup
    return call("sendMessage", payload)


def webhook_secret() -> str:
    """Secret Telegram echoes in X-Telegram-Bot-Api-Secret-Token; also part of the webhook path."""
    explicit = getattr(settings, "TELEGRAM_WEBHOOK_SECRET", "")
    if explicit:
        return explicit
    return hashlib.sha256(f"tg-webhook:{settings.SECRET_KEY}:{settings.TELEGRAM_BOT_TOKEN}".encode()).hexdigest()[:48]


def site_url(path: str = "/") -> str:
    return settings.SITE_URL.rstrip("/") + path


def shop_button(text: str, path: str = "/") -> dict:
    """Inline button that opens the site as a Telegram Mini App."""
    return {"text": text, "web_app": {"url": site_url(path)}}
