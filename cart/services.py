from dataclasses import dataclass
from decimal import Decimal

from django.db import transaction

from catalog.models import ProductVariant
from core.i18n import localized
from .models import Cart, CartItem

MAX_QTY = 99
SESSION_CUSTOMER_KEY = "customer_id"


class CartError(Exception):
    pass


@dataclass
class CartLine:
    item: CartItem
    product_name: str
    size: str
    quantity: int
    price: Decimal
    line_total: Decimal
    available: bool


@dataclass
class CartSummary:
    lines: list[CartLine]
    count: int
    subtotal: Decimal
    has_unavailable: bool


def get_cart(request, create: bool = False) -> Cart | None:
    customer_id = request.session.get(SESSION_CUSTOMER_KEY)
    if customer_id:
        cart = Cart.objects.filter(customer_id=customer_id).first()
        if cart is None and create:
            cart = Cart.objects.create(customer_id=customer_id)
        return cart
    key = request.session.session_key
    if key is None:
        if not create:
            return None
        request.session.save()
        key = request.session.session_key
    cart = Cart.objects.filter(session_key=key).first()
    if cart is None and create:
        cart = Cart.objects.create(session_key=key)
    return cart


def _sellable(variant: ProductVariant) -> bool:
    return variant.is_available and variant.product.is_active


def add_item(cart: Cart, variant_id: int, quantity: int) -> CartItem:
    if quantity < 1:
        raise CartError("quantity")
    variant = ProductVariant.objects.select_related("product").filter(pk=variant_id).first()
    if variant is None or not _sellable(variant):
        raise CartError("unavailable")
    with transaction.atomic():
        item, created = CartItem.objects.select_for_update().get_or_create(
            cart=cart, variant=variant, defaults={"quantity": min(quantity, MAX_QTY)}
        )
        if not created:
            item.quantity = min(item.quantity + quantity, MAX_QTY)
            item.save(update_fields=["quantity"])
    cart.save(update_fields=["updated_at"])
    return item


def set_quantity(cart: Cart, item_id: int, quantity: int) -> None:
    item = cart.items.get(pk=item_id)  # raises CartItem.DoesNotExist for foreign items
    if quantity <= 0:
        item.delete()
        return
    item.quantity = min(quantity, MAX_QTY)
    item.save(update_fields=["quantity"])


def clear(cart: Cart) -> None:
    cart.items.all().delete()


def summarize(cart: Cart | None) -> CartSummary:
    if cart is None:
        return CartSummary([], 0, Decimal("0"), False)
    lines, subtotal, count, has_unavailable = [], Decimal("0"), 0, False
    items = cart.items.select_related("variant__product").prefetch_related("variant__product__images")
    for item in items:
        v = item.variant
        available = _sellable(v)
        line_total = v.price_usd * item.quantity
        lines.append(CartLine(item, localized(v.product, "name"), v.size, item.quantity, v.price_usd, line_total, available))
        count += item.quantity
        if available:
            subtotal += line_total
        else:
            has_unavailable = True
    return CartSummary(lines, count, subtotal, has_unavailable)


def merge_carts(source: Cart, target: Cart) -> None:
    with transaction.atomic():
        for item in source.items.all():
            existing = target.items.filter(variant=item.variant).first()
            if existing:
                existing.quantity = min(existing.quantity + item.quantity, MAX_QTY)
                existing.save(update_fields=["quantity"])
            else:
                CartItem.objects.create(cart=target, variant=item.variant, quantity=item.quantity)
        source.delete()


def cart_count(request) -> int:
    cart = get_cart(request)
    if cart is None:
        return 0
    return sum(cart.items.values_list("quantity", flat=True))
