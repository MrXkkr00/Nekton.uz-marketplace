from django.db import transaction

from cart.models import Cart
from cart.services import SESSION_CUSTOMER_KEY, merge_carts
from .models import Customer
from .phone import normalize_phone

GUEST_ORDERS_KEY = "guest_order_ids"


def upsert_from_telegram(user: dict) -> Customer:
    tg_id = int(user["id"])
    name = " ".join(p for p in (user.get("first_name"), user.get("last_name")) if p).strip()
    lang = "ru" if str(user.get("language_code", "")).startswith("ru") else "uz"
    customer, created = Customer.objects.get_or_create(
        telegram_id=tg_id, defaults={"full_name": name, "username": user.get("username") or "", "language": lang}
    )
    if not created:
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
    """Set the customer's phone. A phone-only customer with that number is merged into this one.

    Raises ValueError for an invalid phone or one owned by another Telegram customer.
    """
    phone = normalize_phone(raw_phone)
    if customer.phone == phone:
        return phone
    other = Customer.objects.filter(phone=phone).exclude(pk=customer.pk).first()
    with transaction.atomic():
        if other is not None:
            if other.telegram_id is not None:
                raise ValueError("taken")
            other.orders.update(customer=customer)
            other_cart = Cart.objects.filter(customer=other).first()
            if other_cart:
                own = Cart.objects.filter(customer=customer).first()
                if own:
                    merge_carts(other_cart, own)
                else:
                    other_cart.customer = customer
                    other_cart.save()
            if not customer.full_name:
                customer.full_name = other.full_name
            other.delete()
        customer.phone = phone
        customer.save()
    return phone
