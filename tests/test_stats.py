from datetime import timedelta
from decimal import Decimal

from django.utils import timezone

from orders.models import Order, OrderItem
from orders.stats import summary


def mk(total, status="new", region="toshkent", items=(("Nekton MSA", 2),), days_ago=0):
    o = Order.objects.create(full_name="A", phone="+998901234567", region=region, address="x",
                             subtotal_usd=Decimal(total), total_usd=Decimal(total), status=status)
    if days_ago:
        Order.objects.filter(pk=o.pk).update(created_at=timezone.now() - timedelta(days=days_ago))
    for name, qty in items:
        OrderItem.objects.create(order=o, product_name=name, size="40g", quantity=qty, price_usd=Decimal("1"))
    return o


def test_summary_excludes_cancelled_and_ranks(db):
    mk("10", items=(("Nekton MSA", 2), ("Nekton S", 5)))
    mk("20", region="andijon", items=(("Nekton S", 1),))
    mk("99", status="cancelled", items=(("Nekton E", 50),))
    mk("7", days_ago=10)
    now = timezone.now()
    s = summary(now - timedelta(days=1), now + timedelta(minutes=1))
    assert s["count"] == 2 and s["total"] == Decimal("30")
    assert s["top_products"][0] == ("Nekton S", 6)
    assert ("andijon", 1, Decimal("20")) in s["by_region"]
    assert all(name != "Nekton E" for name, _ in s["top_products"])
