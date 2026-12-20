import secrets

from django.conf import settings
from django.core.cache import cache
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import redirect, render
from django.utils import translation
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from core.ui_text import t

from .session import (AccountError, authenticate_phone, change_password, claim_phone, get_current_customer,
                      login_customer, logout_customer, register_customer, upsert_from_telegram)
from .telegram_auth import InvalidTelegramData, verify_login_widget, verify_webapp_init_data


def _set_lang(response, lang):
    response.set_cookie(settings.LANGUAGE_COOKIE_NAME, lang, max_age=365 * 86400, samesite="Lax")
    return response


LOGIN_STATE_KEY = "tg_login_state"


def safe_next(request, url: str | None, default: str = "/profile/") -> str:
    if url and url_has_allowed_host_and_scheme(url, {request.get_host()}, require_https=request.is_secure()):
        return url
    return default


def login_page(request, *, error=None, phone="", status=200):
    # Per-session nonce: the widget callback is a GET, so without it anyone could log a victim
    # into the attacker's account with the attacker's own signed Telegram data (login CSRF).
    state = request.session.get(LOGIN_STATE_KEY) or secrets.token_hex(16)
    request.session[LOGIN_STATE_KEY] = state
    nxt = safe_next(request, request.POST.get("next") or request.GET.get("next"))
    return render(request, "customers/login.html", {"bot_username": settings.TELEGRAM_BOT_USERNAME, "state": state,
                                                     "next": nxt, "error": error, "phone": phone}, status=status)


LOGIN_MAX_FAILS = 5
LOGIN_LOCK_SECONDS = 15 * 60


def _client_ip(request) -> str:
    # Cloudflare sits in front of the site and passes the visitor's address in this header.
    return request.META.get("HTTP_CF_CONNECTING_IP") or request.META.get("REMOTE_ADDR", "")


@require_POST
def password_login(request):
    phone = (request.POST.get("phone") or "").strip()[:30]
    key = f"pwlogin:{_client_ip(request)}"
    fails = cache.get(key, 0)
    if fails >= LOGIN_MAX_FAILS:
        return login_page(request, error=t("Juda ko'p urinish. 15 daqiqadan keyin qayta urinib ko'ring"), phone=phone,
                          status=429)
    customer = authenticate_phone(phone, request.POST.get("password") or "")
    if customer is None:
        cache.set(key, fails + 1, LOGIN_LOCK_SECONDS)
        return login_page(request, error=t("Telefon raqami yoki parol noto'g'ri"), phone=phone)
    cache.delete(key)
    nxt = safe_next(request, request.POST.get("next"))
    login_customer(request, customer)
    return _set_lang(redirect(nxt), customer.language)


def register(request):
    if get_current_customer(request) is not None:
        return redirect("/profile/")
    error = None
    data = {"full_name": "", "phone": ""}
    if request.method == "POST":
        data = {"full_name": (request.POST.get("full_name") or "").strip()[:150],
                "phone": (request.POST.get("phone") or "").strip()[:30]}
        try:
            customer = register_customer(full_name=data["full_name"], raw_phone=data["phone"],
                                         password=request.POST.get("password") or "",
                                         confirm=request.POST.get("password2") or "")
        except AccountError as exc:
            error = t(str(exc))
        else:
            login_customer(request, customer)
            return redirect(safe_next(request, request.POST.get("next")))
    return render(request, "customers/register.html", {"error": error, "data": data,
                                                        "next": safe_next(request, request.POST.get("next") or request.GET.get("next"))})


def telegram_widget_callback(request):
    expected = request.session.get(LOGIN_STATE_KEY)
    if not expected or not secrets.compare_digest(expected, request.GET.get("state", "")):
        return HttpResponseForbidden("Kirish so'rovi eskirgan, qaytadan urinib ko'ring")
    try:
        user = verify_login_widget(request.GET.dict(), settings.TELEGRAM_BOT_TOKEN)
    except InvalidTelegramData:
        return HttpResponseForbidden("Telegram ma'lumotlari tasdiqlanmadi")
    del request.session[LOGIN_STATE_KEY]
    nxt = safe_next(request, request.GET.get("next"))
    login_customer(request, upsert_from_telegram(user, current=get_current_customer(request)))
    return redirect(nxt)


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
        lang = request.POST.get("language") if request.POST.get("language") in ("uz", "ru", "en") else customer.language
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
                                                       "saved": request.GET.get("saved"),
                                                       "pw_saved": request.GET.get("pw")})


@require_POST
def profile_password(request):
    customer = get_current_customer(request)
    if customer is None:
        return redirect("/login/?next=/profile/")
    try:
        change_password(customer, current=request.POST.get("current") or "",
                        password=request.POST.get("password") or "", confirm=request.POST.get("password2") or "")
    except AccountError as exc:
        return render(request, "customers/profile.html", {"customer": customer, "pw_error": t(str(exc))})
    return redirect("/profile/?pw=1#password")
