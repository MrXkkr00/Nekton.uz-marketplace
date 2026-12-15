from decimal import Decimal

from django import template

register = template.Library()


@register.filter
def usd(value) -> str:
    if value is None or value == "":
        return ""
    d = Decimal(value)
    text = f"{d:.0f}" if d == d.to_integral_value() else f"{d:.2f}"
    return f"{text} $"
