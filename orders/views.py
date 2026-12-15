from django.http import Http404
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from cart.services import get_cart, summarize
from core.ui_text import t
from customers.session import GUEST_ORDERS_KEY, get_current_customer
from .forms import CheckoutForm
from .models import Order
from .pricing import apply_discount, find_promo
from .services import CheckoutError, place_order

ERRORS = {
    "promo": "Promokod topilmadi",
    "unavailable": "Bu mahsulot hozir mavjud emas, savatdan o'chiring",
}


def _initial(customer):
    if not customer:
        return {}
    return {"full_name": customer.full_name, "phone": customer.phone or ""}


def checkout(request):
    cart = get_cart(request)
    summary = summarize(cart)
    if not summary.lines:
        return redirect("cart:detail")
    customer = get_current_customer(request)
    error = None
    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            source = "telegram" if request.session.get("source") == "telegram" else "site"
            try:
                order = place_order(cart=cart, customer=customer, data=form.cleaned_data, source=source)
            except CheckoutError as exc:
                if str(exc) == "empty":
                    return redirect("cart:detail")
                error = t(ERRORS.get(str(exc), "Mavjud emas"))
            else:
                if customer is None:
                    ids = request.session.get(GUEST_ORDERS_KEY, [])
                    request.session[GUEST_ORDERS_KEY] = (ids + [order.pk])[-50:]
                return redirect("orders:success", number=order.number)
        summary = summarize(cart)
    else:
        form = CheckoutForm(initial=_initial(customer))
    return render(request, "orders/checkout.html", {"form": form, "summary": summary, "error": error})


@require_POST
def promo_preview(request):
    summary = summarize(get_cart(request))
    promo = find_promo(request.POST.get("promo_code"), timezone.localdate())
    ctx = {"summary": summary, "promo": promo}
    if promo:
        ctx["total"] = apply_discount(summary.subtotal, promo.percent)
    elif (request.POST.get("promo_code") or "").strip():
        ctx["not_found"] = True
    return render(request, "orders/_promo_result.html", ctx)


def can_view(request, order: Order) -> bool:
    customer = get_current_customer(request)
    if customer is not None and order.customer_id == customer.pk:
        return True
    return order.pk in request.session.get(GUEST_ORDERS_KEY, [])


def get_visible_order(request, number: str) -> Order:
    try:
        order = Order.objects.get(pk=int(number))
    except (ValueError, Order.DoesNotExist):
        raise Http404
    if not can_view(request, order):
        raise Http404
    return order


def success(request, number):
    return render(request, "orders/success.html", {"order": get_visible_order(request, number)})


def order_list(request):
    customer = get_current_customer(request)
    qs = Order.objects.none()
    if customer is not None:
        qs = Order.objects.filter(customer=customer)
    guest_ids = request.session.get(GUEST_ORDERS_KEY, [])
    if guest_ids:
        qs = qs | Order.objects.filter(pk__in=guest_ids)
    return render(request, "orders/list.html", {"orders": qs.order_by("-created_at")[:100]})


def order_detail(request, number):
    order = get_visible_order(request, number)
    return render(request, "orders/detail.html", {"order": order, "items": order.items.all()})


@require_POST
def reorder(request, number):
    from django.contrib import messages

    from cart.services import CartError, add_item

    order = get_visible_order(request, number)
    cart = get_cart(request, create=True)
    skipped = 0
    for item in order.items.all():
        if item.variant_id is None:
            skipped += 1
            continue
        try:
            add_item(cart, item.variant_id, item.quantity)
        except CartError:
            skipped += 1
    if skipped:
        messages.warning(request, f"{skipped} {t('ta mahsulot hozir mavjud emas')}")
    return redirect("cart:detail")
