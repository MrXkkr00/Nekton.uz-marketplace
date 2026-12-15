"""Import the bot's Tavarlar.xlsx (uz) + Tavarlar_rus.xlsx (ru) into the catalog.

Both files share one layout (row 1 = header):
A category ("2 Stress"), B product ("2.1 Nekton B-Komplex "), C size ("150g"),
D description, E price in USD. Files are paired by row number.
"""
import re
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation

import openpyxl
from django.db import transaction

from catalog.models import Category, Product, ProductVariant

NUM_PREFIX = re.compile(r"^\s*\d+(?:\.\d+)*\.?\s*")
ALIASES = {"calcium plus+": "calcium plus"}


@dataclass
class ImportReport:
    categories_created: int = 0
    categories_updated: int = 0
    products_created: int = 0
    products_updated: int = 0
    variants_created: int = 0
    variants_updated: int = 0
    errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.errors


def _clean(value) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def strip_number(name: str) -> str:
    return NUM_PREFIX.sub("", _clean(name)).strip()


def normalize_product_key(name: str) -> str:
    key = strip_number(name).lower()
    if key.startswith("nekton "):
        key = key[len("nekton "):]
    return ALIASES.get(key, key)


def display_name(raw: str) -> str:
    name = strip_number(raw)
    return name if name.lower().startswith("nekton") else f"Nekton {name}"


def _rows(path):
    ws = openpyxl.load_workbook(path, read_only=True, data_only=True).active
    rows = []
    for idx, row in enumerate(ws.iter_rows(min_row=2, max_col=5, values_only=True), start=2):
        if not any(c not in (None, "") for c in row):
            continue
        rows.append((idx, *[row[i] if i < len(row) else None for i in range(5)]))
    return rows


def _parse(uz_file, ru_file, report: ImportReport):
    uz_rows, ru_rows = _rows(uz_file), _rows(ru_file)
    if len(uz_rows) != len(ru_rows):
        report.errors.append(
            f"uz ({len(uz_rows)}) va ru ({len(ru_rows)}) fayllardagi qatorlar soni mos emas"
        )
    categories: dict[int, dict] = {}
    products: dict[str, dict] = {}
    for (n, cat, name, size, desc, price), (_, cat_ru, name_ru, size_ru, desc_ru, price_ru) in zip(uz_rows, ru_rows):
        size, size_ru = _clean(size), _clean(size_ru)
        if size != size_ru or str(price).strip() != str(price_ru).strip() or (
            normalize_product_key(name) != normalize_product_key(name_ru)
        ):
            report.errors.append(f"Qator {n}: uz/ru mos emas")
            continue
        m = re.match(r"^\s*(\d+)\s+(.*)$", _clean(cat))
        m_ru = re.match(r"^\s*(\d+)\s+(.*)$", _clean(cat_ru))
        if not m or not m_ru or m.group(1) != m_ru.group(1):
            report.errors.append(f"Qator {n}: guruh nomi raqam bilan boshlanmagan yoki uz/ru mos emas")
            continue
        if not name or not size:
            report.errors.append(f"Qator {n}: mahsulot nomi yoki turi bo'sh")
            continue
        try:
            price_d = Decimal(str(price).strip())
            if price_d <= 0:
                raise InvalidOperation
        except (InvalidOperation, ValueError):
            report.errors.append(f"Qator {n}: narx noto'g'ri ({price!r})")
            continue
        pos = int(m.group(1))
        categories.setdefault(pos, {"name_uz": m.group(2).strip(), "name_ru": m_ru.group(2).strip()})
        key = normalize_product_key(name)
        p = products.setdefault(key, {
            "name_uz": display_name(name), "name_ru": display_name(name_ru),
            "description_uz": "", "description_ru": "", "categories": set(), "variants": {},
        })
        p["description_uz"] = p["description_uz"] or _clean(desc)
        p["description_ru"] = p["description_ru"] or _clean(desc_ru)
        p["categories"].add(pos)
        prev = p["variants"].get(size)
        if prev is not None and prev != price_d:
            report.errors.append(f"Qator {n}: {p['name_uz']} {size} narxi boshqa qatordagidan farq qiladi ({prev} / {price_d})")
            continue
        p["variants"].setdefault(size, price_d)
    return categories, products


def _sync(obj, values: dict) -> bool:
    changed = False
    for k, v in values.items():
        if getattr(obj, k) != v:
            setattr(obj, k, v)
            changed = True
    if changed:
        obj.save()
    return changed


def _apply(categories, products, report: ImportReport):
    cat_objs = {}
    for pos, data in sorted(categories.items()):
        obj = Category.objects.filter(position=pos).first()
        if obj is None:
            obj = Category.objects.create(position=pos, **data)
            report.categories_created += 1
        elif _sync(obj, data):
            report.categories_updated += 1
        cat_objs[pos] = obj

    for key, data in products.items():
        fields = {k: data[k] for k in ("name_uz", "name_ru", "description_uz", "description_ru")}
        product = Product.objects.filter(import_key=key).first()
        if product is None:
            product = Product.objects.create(import_key=key, **fields)
            report.products_created += 1
            created = True
        else:
            created = False
        changed = False if created else _sync(product, fields)
        existing_cats = set(product.categories.values_list("position", flat=True))
        missing = [cat_objs[pos] for pos in data["categories"] if pos not in existing_cats]
        if missing:
            product.categories.add(*missing)
            changed = True
        if changed and not created:
            report.products_updated += 1

        existing = {v.size: v for v in product.variants.all()}
        for position, (size, price) in enumerate(data["variants"].items()):
            v = existing.get(size)
            if v is None:
                ProductVariant.objects.create(product=product, size=size, price_usd=price, position=position)
                report.variants_created += 1
            elif v.price_usd != price:
                v.price_usd = price
                v.save(update_fields=["price_usd"])
                report.variants_updated += 1


def run_import(uz_file, ru_file, *, dry_run: bool) -> ImportReport:
    report = ImportReport()
    try:
        categories, products = _parse(uz_file, ru_file, report)
    except Exception as exc:  # unreadable / not an xlsx
        report.errors.append(f"Faylni o'qib bo'lmadi: {exc}")
        return report
    with transaction.atomic():
        _apply(categories, products, report)
        if dry_run or report.errors:
            transaction.set_rollback(True)
    return report
