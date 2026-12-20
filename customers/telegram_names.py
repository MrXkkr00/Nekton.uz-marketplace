"""Fill empty names of bot subscribers from Telegram (getChat).

Old bot subscribers were imported from reklama.txt, which held only Telegram IDs, so their rows in the
admin had no name, phone or username. getChat returns first/last name and username for anyone who
has started the bot and not blocked it.
"""
import time

from tgbot import api

from .models import Customer


def fill_names_from_telegram(customers, pause: float = 0.05) -> dict:
    result = {"updated": 0, "unchanged": 0, "failed": 0}
    for c in customers:
        if not c.telegram_id:
            continue
        try:
            chat = api.call("getChat", {"chat_id": c.telegram_id}, timeout=(3, 5))
        except api.TelegramError as e:
            result["failed"] += 1
            if e.blocked and not c.bot_blocked:
                Customer.objects.filter(pk=c.pk).update(bot_blocked=True)
            continue
        except Exception:  # network trouble: skip this one
            result["failed"] += 1
            continue
        fields = []
        name = " ".join(p for p in (chat.get("first_name"), chat.get("last_name")) if p).strip()
        if name and not c.full_name:
            c.full_name = name[:150]
            fields.append("full_name")
        if chat.get("username") and c.username != chat["username"]:
            c.username = chat["username"]
            fields.append("username")
        if fields:
            c.save(update_fields=fields)
            result["updated"] += 1
        else:
            result["unchanged"] += 1
        time.sleep(pause)
    return result
