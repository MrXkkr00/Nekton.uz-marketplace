import hmac
import json

from django.http import HttpResponse, HttpResponseForbidden
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .api import webhook_secret
from .handlers import handle_update


@csrf_exempt
@require_POST
def webhook(request, secret: str):
    expected = webhook_secret()
    header = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
    if not (hmac.compare_digest(secret, expected) and hmac.compare_digest(header, expected)):
        return HttpResponseForbidden()
    try:
        update = json.loads(request.body or b"{}")
    except ValueError:
        return HttpResponse("ok")
    if isinstance(update, dict):
        handle_update(update)
    return HttpResponse("ok")
