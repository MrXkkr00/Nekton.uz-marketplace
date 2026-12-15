from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from .models import PromoCode

CENT = Decimal("0.01")


def find_promo(code: str | None, today: date) -> PromoCode | None:
    code = (code or "").strip().upper()
    if not code:
        return None
    promo = PromoCode.objects.filter(code=code).first()
    return promo if promo and promo.is_valid(today) else None


def apply_discount(subtotal: Decimal, percent: int) -> Decimal:
    total = Decimal(subtotal) * (Decimal(100) - Decimal(percent)) / Decimal(100)
    return total.quantize(CENT, rounding=ROUND_HALF_UP)
