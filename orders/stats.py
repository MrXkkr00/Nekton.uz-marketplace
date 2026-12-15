from datetime import datetime
from decimal import Decimal

from django.db.models import Count, Sum

from .models import Order, OrderItem


def summary(start: datetime, end: datetime) -> dict:
    orders = Order.objects.filter(created_at__gte=start, created_at__lt=end).exclude(status=Order.Status.CANCELLED)
    agg = orders.aggregate(count=Count("id"), total=Sum("total_usd"))
    top = (OrderItem.objects.filter(order__in=orders).values("product_name")
           .annotate(qty=Sum("quantity")).order_by("-qty", "product_name")[:5])
    regions = orders.values("region").annotate(n=Count("id"), s=Sum("total_usd")).order_by("-s")
    return {
        "count": agg["count"] or 0,
        "total": agg["total"] or Decimal("0"),
        "top_products": [(r["product_name"], r["qty"]) for r in top],
        "by_region": [(r["region"], r["n"], r["s"]) for r in regions],
    }
