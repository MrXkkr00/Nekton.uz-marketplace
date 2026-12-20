from django.db import transaction

from cart.models import Cart
from cart.services import SESSION_CUSTOMER_KEY, merge_carts
from .models import Customer
from .phone import normalize_phone

GUEST_ORDERS_KEY = "guest_order_ids"


def upsert_from_telegram(user: dict, current: Customer | None = None) -> Customer:
    tg_id = int(user["id"])
    name = " ".join(p for p in (user.get("first_name"), user.get("last_name")) if p).strip()
    lang = "ru" if str(user.get("language_code", "")).startswith("ru") else "uz"
    if current is not None and current.telegram_id is None and not Customer.objects.filter(telegram_id=tg_id).exists():
        # A signed-in phone/password account links its Telegram: both are proven, so one record.
        current.telegram_id = tg_id
        current.username = user.get("username") or current.username
        current.full_name = current.full_name or name
        current.save(update_fields=["telegram_id", "username", "full_name"])
        return current
    customer, created = Customer.objects.get_or_create(
        telegram_id=tg_id, defaults={"full_name": name, "username": user.get("username") or "", "language": lang}
    )
    if created:
        from django.db import transaction
        from tgbot.notify import notify_group_new_customer

        transaction.on_commit(lambda: notify_group_new_customer(customer.pk, "sayt / Mini App"))
    else:
        changed = False
        if user.get("username") and customer.username != user["username"]:
            customer.username = user["username"]
            changed = True
        if not customer.full_name and name:
            customer.full_name = name
            changed = True
        if changed:
            customer.save()
    return customer


def get_current_customer(request) -> Customer | None:
    if not hasattr(request, "_current_customer"):
        cid = request.session.get(SESSION_CUSTOMER_KEY)
        request._current_customer = Customer.objects.filter(pk=cid).first() if cid else None
    return request._current_customer


def login_customer(request, customer: Customer) -> None:
    from orders.models import Order

    old_key = request.session.session_key
    guest_cart = Cart.objects.filter(session_key=old_key).first() if old_key else None
    guest_orders = request.session.get(GUEST_ORDERS_KEY, [])
    request.session.cycle_key()
    request.session[SESSION_CUSTOMER_KEY] = customer.pk
    request._current_customer = customer
    with transaction.atomic():
        if guest_cart:
            own = Cart.objects.filter(customer=customer).first()
            if own:
                merge_carts(guest_cart, own)
            else:
                guest_cart.session_key = None
                guest_cart.customer = customer
                guest_cart.save()
        if guest_orders:
            Order.objects.filter(pk__in=guest_orders, customer__isnull=True).update(customer=customer)
            Order.objects.filter(pk__in=guest_orders, customer__telegram_id__isnull=True).update(customer=customer)


def logout_customer(request) -> None:
    request.session.flush()
    request._current_customer = None


def claim_phone(customer: Customer, raw_phone: str) -> str:
    """Set the customer's phone.

    Raises ValueError("taken") when another customer already has it: without SMS verification
    a typed phone number is no proof of ownership, so records are never merged by phone.
    """
    phone = normalize_phone(raw_phone)
    if customer.phone == phone:
        return phone
    if Customer.objects.filter(phone=phone).exclude(pk=customer.pk).exists():
        raise ValueError("taken")
    customer.phone = phone
    customer.save(update_fields=["phone"])
    return phone


MIN_PASSWORD_LEN = 6


class AccountError(ValueError):
    """Carries an Uzbek UI message key (translated with core.ui_text.t)."""


def check_new_password(password: str, confirm: str) -> None:
    if len(password or "") < MIN_PASSWORD_LEN:
        raise AccountError("Parol kamida 6 ta belgidan iborat bo'lsin")
    if password != confirm:
        raise AccountError("Parollar bir xil emas")


def register_customer(*, full_name: str, raw_phone: str, password: str, confirm: str) -> Customer:
    """Create a site account (phone + password) for people without Telegram."""
    full_name = (full_name or "").strip()[:150]
    if not full_name:
        raise AccountError("Ismingizni kiriting")
    try:
        phone = normalize_phone(raw_phone)
    except ValueError:
        raise AccountError("Telefon raqami noto'g'ri")
    check_new_password(password, confirm)
    with transaction.atomic():
        existing = Customer.objects.select_for_update().filter(phone=phone).first()
        if existing is not None:
            if existing.password:
                raise AccountError("Bu raqam bilan akkaunt bor. Parol bilan kiring")
            if existing.telegram_id:
                raise AccountError("Bu raqam Telegram akkauntiga bog'langan. Telegram orqali kiring va profilda parol o'rnating")
            # A guest record (checkout without login). A typed phone is no proof of ownership, so its
            # past orders stay with it (each order keeps its own phone copy); only the number moves.
            existing.phone = None
            existing.save(update_fields=["phone"])
        customer = Customer(full_name=full_name, phone=phone)
        customer.set_password(password)
        customer.save()
    from tgbot.notify import notify_group_new_customer

    transaction.on_commit(lambda: notify_group_new_customer(customer.pk, "sayt (parol)"))
    return customer


def authenticate_phone(raw_phone: str, password: str) -> Customer | None:
    try:
        phone = normalize_phone(raw_phone)
    except ValueError:
        return None
    customer = Customer.objects.filter(phone=phone).exclude(password="").first()
    if customer is None or not customer.check_password(password or ""):
        return None
    return customer


def change_password(customer: Customer, *, current: str, password: str, confirm: str) -> None:
    if customer.password and not customer.check_password(current or ""):
        raise AccountError("Joriy parol noto'g'ri")
    if not customer.phone:
        raise AccountError("Avval telefon raqamingizni kiriting: u saytga kirish uchun login bo'ladi")
    check_new_password(password, confirm)
    customer.set_password(password)
    customer.save(update_fields=["password"])
