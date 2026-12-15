import io

import openpyxl
from django.utils import timezone

from core.regions import region_label


def _book(header, rows) -> bytes:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(header)
    for row in rows:
        ws.append(row)
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()


def orders_xlsx(qs) -> bytes:
    header = ["Raqam", "Sana", "Mijoz", "Telefon", "Viloyat", "Manzil", "Mahsulotlar", "Promokod",
              "Chegirma %", "Summa $", "Jami $", "Holat", "Manba", "Izoh"]
    rows = []
    for o in qs.prefetch_related("items"):
        items = "; ".join(f"{i.product_name} {i.size} × {i.quantity}" for i in o.items.all())
        rows.append([o.number, timezone.localtime(o.created_at).strftime("%d.%m.%Y %H:%M"), o.full_name, o.phone,
                     region_label(o.region, "uz"), o.address, items, o.promo_code, o.discount_percent,
                     float(o.subtotal_usd), float(o.total_usd), o.get_status_display(), o.get_source_display(),
                     o.comment])
    return _book(header, rows)


def customers_xlsx(qs) -> bytes:
    from django.db.models import Count, Sum

    header = ["Ism", "Telefon", "Telegram", "Telegram ID", "Ro'yxatdan o'tgan", "Buyurtmalar", "Jami $"]
    qs = qs.annotate(_n=Count("orders"), _sum=Sum("orders__total_usd"))
    rows = [[c.full_name, c.phone or "", f"@{c.username}" if c.username else "", c.telegram_id or "",
             timezone.localtime(c.created_at).strftime("%d.%m.%Y"), c._n, float(c._sum or 0)] for c in qs]
    return _book(header, rows)


def xlsx_response(content: bytes, filename: str):
    from django.http import HttpResponse

    resp = HttpResponse(content, content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    resp["Content-Disposition"] = f'attachment; filename="{filename}"'
    return resp
