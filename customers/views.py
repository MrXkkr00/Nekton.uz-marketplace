from django.conf import settings
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import redirect, render
from django.utils import translation
from django.views.decorators.http import require_POST

from core.ui_text import t
from .session import claim_phone, get_current_customer, login_customer, logout_customer, upsert_from_telegram
from .telegram_auth import InvalidTelegramData, verify_login_widget, verify_webapp_init_data


def _set_lang(response, lang):
    response.set_cookie(settings.LANGUAGE_COOKIE_NAME, lang, max_age=365 * 86400, samesite="Lax")
    return response


def login_page(request):
    return render(request, "customers/login.html", {"bot_username": settings.TELEGRAM_BOT_USERNAME,
                                                     "next": request.GET.get("next", "/profile/")})


def telegram_widget_callback(request):
    try:
        user = verify_login_widget(request.GET.dict(), settings.TELEGRAM_BOT_TOKEN)
    except InvalidTelegramData:
        return HttpResponseForbidden("Telegram ma'lumotlari tasdiqlanmadi")
    login_customer(request, upsert_from_telegram(user))
    nxt = request.GET.get("next") or "/profile/"
    return redirect(nxt if nxt.startswith("/") and not nxt.startswith("//") else "/profile/")


@require_POST
def telegram_webapp_auth(request):
    try:
        user = verify_webapp_init_data(request.POST.get("init_data", ""), settings.TELEGRAM_BOT_TOKEN)
    except InvalidTelegramData:
        return JsonResponse({"ok": False}, status=403)
    customer = upsert_from_telegram(user)
    login_customer(request, customer)
    request.session["source"] = "telegram"
    return _set_lang(JsonResponse({"ok": True}), customer.language)


@require_POST
def logout_view(request):
    logout_customer(request)
    return redirect("/")


def profile(request):
    customer = get_current_customer(request)
    if customer is None:
        return login_page(request)
    error = None
    if request.method == "POST":
        name = (request.POST.get("full_name") or "").strip()[:150]
        lang = request.POST.get("language") if request.POST.get("language") in ("uz", "ru") else customer.language
        raw_phone = (request.POST.get("phone") or "").strip()
        if raw_phone:
            try:
                claim_phone(customer, raw_phone)
            except ValueError as exc:
                error = t("Bu telefon raqami boshqa mijozga tegishli") if str(exc) == "taken" else t("Telefon raqami noto'g'ri")
        if error is None:
            customer.full_name = name or customer.full_name
            customer.language = lang
            customer.save()
            translation.activate(lang)
            resp = redirect("/profile/?saved=1")
            return _set_lang(resp, lang)
    return render(request, "customers/profile.html", {"customer": customer, "error": error,
                                                       "saved": request.GET.get("saved")})
