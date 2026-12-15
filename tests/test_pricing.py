from datetime import date
from decimal import Decimal

import pytest

from orders.models import PromoCode
from orders.pricing import apply_discount, find_promo

TODAY = date(2026, 12, 15)


@pytest.mark.parametrize("raw", ["NEKTONUZBEKISTAN10", " nektonuzbekistan10 "])
def test_promo_found(db, raw):
    PromoCode.objects.create(code="NEKTONUZBEKISTAN10", percent=10)
    assert find_promo(raw, TODAY).percent == 10


@pytest.mark.parametrize("raw", ["", "  ", "NEKTON", "NEKTONUZBEKISTAN1", "XNEKTONUZBEKISTAN10", None])
def test_promo_rejected(db, raw):
    PromoCode.objects.create(code="NEKTONUZBEKISTAN10", percent=10)
    assert find_promo(raw, TODAY) is None


def test_expired_and_inactive_rejected(db):
    PromoCode.objects.create(code="OLD", percent=5, valid_until=date(2026, 12, 14))
    PromoCode.objects.create(code="OFF", percent=5, is_active=False)
    PromoCode.objects.create(code="LASTDAY", percent=5, valid_until=TODAY)
    assert find_promo("OLD", TODAY) is None
    assert find_promo("OFF", TODAY) is None
    assert find_promo("lastday", TODAY).code == "LASTDAY"


def test_code_saved_uppercase(db):
    assert PromoCode.objects.create(code=" summer5 ", percent=5).code == "SUMMER5"


def test_apply_discount():
    assert apply_discount(Decimal("38"), 10) == Decimal("34.20")
    assert apply_discount(Decimal("0.05"), 50) == Decimal("0.03")
    assert apply_discount(Decimal("19"), 0) == Decimal("19.00")


def test_order_number_and_line_total(db):
    from orders.models import Order, OrderItem
    o = Order.objects.create(full_name="A", phone="+998901234567", region="toshkent", address="x",
                             subtotal_usd=Decimal("20"), total_usd=Decimal("20"))
    item = OrderItem.objects.create(order=o, product_name="Nekton S", size="30g", quantity=3, price_usd=Decimal("7"))
    assert o.number == f"{o.id:05d}"
    assert item.line_total == Decimal("21")
    assert o.status == "new" and o.source == "site" and o.telegram_notified is False
