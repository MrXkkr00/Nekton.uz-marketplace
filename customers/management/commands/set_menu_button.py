import requests
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Set the bot's menu button to open the site as a Telegram Mini App (bot code is not changed)."

    def add_arguments(self, parser):
        parser.add_argument("--url", default="https://nekton.uz/")
        parser.add_argument("--text", default="Do'kon")

    def handle(self, url, text, **opts):
        if not settings.TELEGRAM_BOT_TOKEN:
            raise CommandError("TELEGRAM_BOT_TOKEN is not set")
        if not url.startswith("https://"):
            raise CommandError("Mini App URL must be https://")
        resp = requests.post(
            f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/setChatMenuButton",
            json={"menu_button": {"type": "web_app", "text": text, "web_app": {"url": url}}},
            timeout=10,
        )
        if resp.status_code != 200 or not resp.json().get("ok"):
            raise CommandError(f"Telegram error: {resp.text[:300]}")
        self.stdout.write(self.style.SUCCESS(f"Menu button set: {text} → {url}"))
