from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from tgbot import api
from tgbot.texts import COMMANDS


class Command(BaseCommand):
    help = ("Connect the bot to this site: webhook, command list, menu button (Mini App). "
            "Run once after deploy and after changing the domain or token.")

    def add_arguments(self, parser):
        parser.add_argument("--delete", action="store_true", help="Remove the webhook (to go back to the old bot)")
        parser.add_argument("--menu-text", default="Do'kon")

    def handle(self, delete, menu_text, **opts):
        if not settings.TELEGRAM_BOT_TOKEN:
            raise CommandError("TELEGRAM_BOT_TOKEN .env faylida yo'q")
        try:
            me = api.call("getMe")
            self.stdout.write(f"Bot: @{me.get('username')}")
            if delete:
                api.call("deleteWebhook", {"drop_pending_updates": False})
                self.stdout.write(self.style.SUCCESS("Webhook o'chirildi"))
                return
            site = settings.SITE_URL.rstrip("/")
            if not site.startswith("https://"):
                raise CommandError("SITE_URL https:// bilan boshlanishi kerak (.env)")
            secret = api.webhook_secret()
            api.call("setWebhook", {
                "url": f"{site}/tg/webhook/{secret}/",
                "secret_token": secret,
                "allowed_updates": ["message", "callback_query", "my_chat_member"],
                "max_connections": 10,
            })
            self.stdout.write(self.style.SUCCESS(f"Webhook: {site}/tg/webhook/…/"))
            for lang, cmds in COMMANDS.items():
                payload = {"commands": [{"command": c, "description": d} for c, d in cmds]}
                if lang != "uz":
                    payload["language_code"] = lang
                api.call("setMyCommands", payload)
            self.stdout.write(self.style.SUCCESS("Buyruqlar ro'yxati o'rnatildi"))
            api.call("setChatMenuButton", {"menu_button": {"type": "web_app", "text": menu_text,
                                                           "web_app": {"url": site + "/"}}})
            self.stdout.write(self.style.SUCCESS(f"Menyu tugmasi: {menu_text} → {site}/"))
            info = api.call("getWebhookInfo")
            if info.get("last_error_message"):
                self.stdout.write(self.style.WARNING(f"Telegram oxirgi xato: {info['last_error_message']}"))
        except api.TelegramError as e:
            raise CommandError(str(e))
