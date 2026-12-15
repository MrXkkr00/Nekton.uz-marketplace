import io

import openpyxl

from .models import Category

HEADER = ["Categoryasi", "Dori nomi", "Turi", "Dori haqida ma'lumot", "Narxi"]


def products_xlsx(lang: str) -> bytes:
    """Export the catalog in the bot's Tavarlar(.._rus).xlsx layout, one file per language.

    One row per (category, variant); uz and ru files list rows in the same order so they
    pair by row number on re-import.
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(HEADER)
    cats = Category.objects.prefetch_related("products__variants").order_by("position", "id")
    for cat in cats:
        cat_name = (getattr(cat, f"name_{lang}") or cat.name_uz) if lang == "ru" else cat.name_uz
        for p in sorted(cat.products.all(), key=lambda p: (p.name_uz, p.id)):
            name = (p.name_ru or p.name_uz) if lang == "ru" else p.name_uz
            desc = (p.description_ru or p.description_uz) if lang == "ru" else p.description_uz
            for v in p.variants.all():
                ws.append([f"{cat.position} {cat_name}", name, v.size, desc, float(v.price_usd)])
    out = io.BytesIO()
    wb.save(out)
    return out.getvalue()
