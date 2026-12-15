import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl


class InvalidTelegramData(Exception):
    pass


def _check(fields: dict, secret: bytes, max_age: int, now: int | None) -> None:
    received = fields.pop("hash", None)
    if not received:
        raise InvalidTelegramData("hash missing")
    dcs = "\n".join(f"{k}={v}" for k, v in sorted(fields.items()))
    expected = hmac.new(secret, dcs.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, str(received)):
        raise InvalidTelegramData("bad hash")
    try:
        auth_date = int(fields.get("auth_date", 0))
    except ValueError:
        raise InvalidTelegramData("bad auth_date")
    if (now or int(time.time())) - auth_date > max_age:
        raise InvalidTelegramData("expired")


def verify_webapp_init_data(init_data: str, bot_token: str, max_age: int = 86400, now: int | None = None) -> dict:
    """Validate Telegram.WebApp.initData and return its `user` dict."""
    if not bot_token:
        raise InvalidTelegramData("bot token not configured")
    fields = dict(parse_qsl(init_data or "", keep_blank_values=True))
    secret = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
    _check(fields, secret, max_age, now)
    try:
        user = json.loads(fields["user"])
        int(user["id"])
    except (KeyError, ValueError, TypeError):
        raise InvalidTelegramData("user missing")
    return user


def verify_login_widget(data: dict, bot_token: str, max_age: int = 86400, now: int | None = None) -> dict:
    """Validate Telegram Login Widget callback data and return the user fields."""
    if not bot_token:
        raise InvalidTelegramData("bot token not configured")
    allowed = {"id", "first_name", "last_name", "username", "photo_url", "auth_date", "hash"}
    fields = {k: str(v) for k, v in data.items() if k in allowed}
    secret = hashlib.sha256(bot_token.encode()).digest()
    _check(fields, secret, max_age, now)
    try:
        fields["id"] = int(fields["id"])
    except (KeyError, ValueError):
        raise InvalidTelegramData("id missing")
    return fields
