from django.db import transaction
from django.db.models import F
from django.utils import timezone

from cart.models import Cart
from cart.services import summarize
from customers.models import Customer
from customers.session import claim_phone
from .models import Order, OrderItem, PromoCode
from .pricing import apply_discount, find_promo


class CheckoutError(Exception):
    pass


def _customer_for_guest(phone: str, name: str) -> Customer | None:
    existing = Customer.objects.filter(phone=phone).first()
    if existing is None:
        return Customer.objects.create(phone=phone, full_name=name)
    # A Telegram or password account's order list must only show orders they placed themselves.
    return existing if existing.telegram_id is None and not existing.password else None


def place_order(*, cart: Cart, customer: Customer | None, data: dict, source: str) -> Order:
    from tgbot.notify import notify_customer_order_created
    from .telegram import notify_new_order

    with transaction.atomic():
        cart = Cart.objects.select_for_update().get(pk=cart.pk)
        summary = summarize(cart)
        if not summary.lines:
            raise CheckoutError("empty")
        if summary.has_unavailable:
            raise CheckoutError("unavailable")
        promo = None
        if (data.get("promo_code") or "").strip():
            promo = find_promo(data["promo_code"], timezone.localdate())
            if promo is None:
                raise CheckoutError("promo")
        percent = promo.percent if promo else 0

        if customer is not None:
            if not customer.phone:
                try:
                    claim_phone(customer, data["phone"])
                except ValueError:
                    pass
        else:
            customer = _customer_for_guest(data["phone"], data["full_name"])

        order = Order.objects.create(
            customer=customer, full_name=data["full_name"], phone=data["phone"], region=data["region"],
            address=data["address"], lat=data.get("lat"), lon=data.get("lon"), comment=data.get("comment", ""),
            promo_code=promo.code if promo else "", discount_percent=percent,
            subtotal_usd=summary.subtotal, total_usd=apply_discount(summary.subtotal, percent), source=source,
        )
        OrderItem.objects.bulk_create([
            OrderItem(order=order, variant=line.item.variant, product_name=line.item.variant.product.name_uz,
                      size=line.size, quantity=line.quantity, price_usd=line.price)
            for line in summary.lines
        ])
        if promo:
            PromoCode.objects.filter(pk=promo.pk).update(used_count=F("used_count") + 1)
        cart.items.all().delete()
        order_id = order.id
        transaction.on_commit(lambda: notify_new_order(order_id))
        transaction.on_commit(lambda: notify_customer_order_created(order_id))
    return order
