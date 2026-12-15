from django.http import Http404, HttpResponse, HttpResponseBadRequest
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from core.ui_text import t
from .models import CartItem
from .services import CartError, add_item, cart_count, clear, get_cart, set_quantity, summarize


def _int(value, default=0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _lines_response(request):
    resp = render(request, "cart/_lines.html", {"summary": summarize(get_cart(request))})
    resp["HX-Trigger"] = "cartChanged"
    return resp


def detail(request):
    return render(request, "cart/cart.html", {"summary": summarize(get_cart(request))})


@require_POST
def add(request):
    cart = get_cart(request, create=True)
    try:
        add_item(cart, _int(request.POST.get("variant_id")), _int(request.POST.get("quantity"), 1))
    except CartError:
        return HttpResponseBadRequest(t("Mavjud emas"))
    if request.headers.get("HX-Request"):
        resp = HttpResponse(status=200)
        resp["HX-Trigger"] = "cartChanged"
        return resp
    return redirect("cart:detail")


@require_POST
def update(request, item_id: int):
    cart = get_cart(request)
    if cart is None:
        raise Http404
    try:
        set_quantity(cart, item_id, _int(request.POST.get("quantity"), 1))
    except CartItem.DoesNotExist:
        raise Http404
    if request.headers.get("HX-Request"):
        return _lines_response(request)
    return redirect("cart:detail")


@require_POST
def clear_view(request):
    cart = get_cart(request)
    if cart:
        clear(cart)
    if request.headers.get("HX-Request"):
        return _lines_response(request)
    return redirect("cart:detail")


def badge(request):
    return render(request, "cart/_badge.html", {"cart_count": cart_count(request)})
