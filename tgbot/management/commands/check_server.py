import sys

import django
from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import connection

from tgbot import api


class Command(BaseCommand):
    help = "Hosting check: Python, Django, database, Telegram token, group, webhook."

    def ok(self, msg):
        self.stdout.write(self.style.SUCCESS("✔ " + msg))

    def bad(self, msg):
        self.stdout.write(self.style.ERROR("✘ " + msg))

    def handle(self, **opts):
        v = sys.version_info
        (self.ok if v >= (3, 10) else self.bad)(f"Python {v.major}.{v.minor}.{v.micro} (kerak: 3.10+)")
        self.ok(f"Django {django.get_version()}")
        try:
            with connection.cursor() as cur:
                cur.execute("SELECT 1")
            self.ok(f"Baza: {connection.vendor} {'.'.join(map(str, connection.get_database_version()))}")
        except Exception as e:
            self.bad(f"Baza ulanmadi: {e}")
        (self.ok if not settings.DEBUG else self.bad)(f"DEBUG={'1' if settings.DEBUG else '0'} (saytda 0 bo'lishi kerak)")
        self.ok(f"SITE_URL={settings.SITE_URL}") if settings.SITE_URL.startswith("https://") else self.bad(
            f"SITE_URL https:// bilan boshlanmaydi: {settings.SITE_URL!r}")
        if not settings.TELEGRAM_BOT_TOKEN:
            self.bad("TELEGRAM_BOT_TOKEN yo'q")
            return
        try:
            me = api.call("getMe")
            self.ok(f"Bot tokeni ishlaydi: @{me['username']}")
            if settings.TELEGRAM_BOT_USERNAME and settings.TELEGRAM_BOT_USERNAME.lstrip("@") != me["username"]:
                self.bad(f"TELEGRAM_BOT_USERNAME ({settings.TELEGRAM_BOT_USERNAME}) botnikiga mos emas")
        except api.TelegramError as e:
            self.bad(f"Bot tokeni ishlamadi: {e}")
            return
        from tgbot.notify import group_id

        gid = group_id()
        if gid:
            try:
                chat = api.call("getChat", {"chat_id": gid})
                self.ok(f"Buyurtmalar guruhi: {chat.get('title')}")
            except api.TelegramError as e:
                self.bad(f"Guruhga ulanmadi ({gid}): {e.description}. Bot guruhga qo'shilganmi?")
        else:
            self.bad("Buyurtmalar guruhi ID yo'q (TELEGRAM_GROUP_ID)")
        info = api.call("getWebhookInfo")
        if info.get("url"):
            self.ok("Webhook o'rnatilgan" + (f" — oxirgi xato: {info['last_error_message']}" if info.get("last_error_message") else ""))
        else:
            self.bad("Webhook o'rnatilmagan: python manage.py setup_telegram")
