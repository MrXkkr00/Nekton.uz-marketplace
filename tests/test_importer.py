from decimal import Decimal
from pathlib import Path

import pytest

from catalog.models import Category, Product, ProductVariant
from importer.excel import normalize_product_key, run_import

FIX = Path(__file__).parent / "fixtures"


@pytest.fixture
def uz_xlsx():
    return FIX / "tavarlar_uz.xlsx"


@pytest.fixture
def ru_xlsx():
    return FIX / "tavarlar_ru.xlsx"


def test_key_merges_duplicates():
    assert normalize_product_key("29.3 Calcium plus+") == normalize_product_key("23.3 Nekton Calcium Plus ")
    assert normalize_product_key("3.3 Nekton MSA") == "msa"
    assert normalize_product_key("4.2 Nekton MSA ") == "msa"


def test_key_keeps_distinct_products():
    assert normalize_product_key("1.1 Nekton Pre-Vital+") != normalize_product_key("1.1 Nekton Pre-Vital")
    assert normalize_product_key("2.1 Nekton Calcium") != normalize_product_key("2.1 Nekton Calcium Plus")


def test_import_creates_merged_products(db, uz_xlsx, ru_xlsx):
    r = run_import(uz_xlsx, ru_xlsx, dry_run=False)
    assert r.ok, r.errors
    assert Product.objects.count() == 3
    assert Category.objects.count() == 5
    msa = Product.objects.get(import_key="msa")
    assert msa.categories.count() == 2
    assert msa.name_uz == "Nekton MSA"
    assert msa.name_ru and msa.description_ru and msa.description_uz
    assert [v.size for v in msa.variants.all()] == ["40g", "80g"]
    assert msa.variants.get(size="80g").price_usd == Decimal("10")
    calc = Product.objects.get(import_key="calcium plus")
    assert calc.name_uz == "Nekton Calcium Plus"
    assert calc.categories.count() == 2


def test_category_parsed(db, uz_xlsx, ru_xlsx):
    run_import(uz_xlsx, ru_xlsx, dry_run=False)
    c = Category.objects.get(position=3)
    assert c.name_uz == "Tullov uchun"
    assert c.name_ru and not c.name_ru[0].isdigit()


def test_dry_run_saves_nothing(db, uz_xlsx, ru_xlsx):
    r = run_import(uz_xlsx, ru_xlsx, dry_run=True)
    assert r.ok and r.products_created == 3 and r.categories_created == 5
    assert r.products_updated == 0
    assert Product.objects.count() == 0 and Category.objects.count() == 0


def test_second_run_is_idempotent(db, uz_xlsx, ru_xlsx):
    run_import(uz_xlsx, ru_xlsx, dry_run=False)
    r = run_import(uz_xlsx, ru_xlsx, dry_run=False)
    assert (r.products_created, r.variants_created, r.categories_created) == (0, 0, 0)
    assert (r.products_updated, r.variants_updated, r.categories_updated) == (0, 0, 0)
    assert ProductVariant.objects.count() == 3 + 2 + 2


def test_price_change_updates_variant(db, uz_xlsx, ru_xlsx):
    run_import(uz_xlsx, ru_xlsx, dry_run=False)
    ProductVariant.objects.filter(product__import_key="msa", size="40g").update(price_usd=Decimal("99"))
    r = run_import(uz_xlsx, ru_xlsx, dry_run=False)
    assert r.variants_updated == 1
    assert ProductVariant.objects.get(product__import_key="msa", size="40g").price_usd == Decimal("6")


def test_misaligned_files_rollback(db, uz_xlsx):
    r = run_import(uz_xlsx, FIX / "tavarlar_ru_shifted.xlsx", dry_run=False)
    assert not r.ok
    assert any("mos emas" in e for e in r.errors)
    assert Product.objects.count() == 0
