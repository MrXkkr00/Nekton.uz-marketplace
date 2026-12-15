from django.test import Client

from catalog.models import Category, Product
from catalog.translations_en import CATEGORIES_EN, PRODUCTS_EN, fill_english


def en_client():
    c = Client()
    c.cookies["django_language"] = "en"
    return c


def test_english_ui_and_fallback_to_uzbek(db, product_factory, category_factory):
    p = product_factory(name="Nekton MSA", description_uz="Minerallar", categories=[category_factory("Stress")])
    html = en_client().get(f"/p/{p.slug}/").content.decode()
    assert 'lang="en"' in html and "Add to cart" in html and "Minerallar" in html


def test_english_product_fields_used(db, product_factory):
    p = product_factory(name="Nekton MSA", description_uz="Minerallar")
    p.description_en = "Minerals for birds"
    p.save()
    assert "Minerals for birds" in en_client().get(f"/p/{p.slug}/").content.decode()


def test_fill_english_only_fills_empty_fields(db):
    cat = Category.objects.create(name_uz="Tullov uchun")
    kept = Category.objects.create(name_uz="Stress", name_en="Stress (admin)")
    p = Product.objects.create(name_uz="Nekton MSA", import_key="msa")
    fill_english(Category, Product)
    cat.refresh_from_db(); kept.refresh_from_db(); p.refresh_from_db()
    assert cat.name_en == "Moulting" and kept.name_en == "Stress (admin)"
    assert p.name_en == "Nekton MSA" and p.description_en == PRODUCTS_EN["msa"]



def test_search_finds_english_text(db, product_factory, category_factory):
    p = product_factory(name="Nekton MSA", categories=[category_factory()])
    p.description_en = "prevents rickets"
    p.save()
    assert "Nekton MSA" in en_client().get("/search/?q=rickets").content.decode()


def test_products_count_plural():
    from django.utils import translation

    from core.templatetags.ui import products_count
    with translation.override("ru"):
        assert [products_count(n) for n in (1, 2, 5, 11, 21)] == ["1 товар", "2 товара", "5 товаров", "11 товаров", "21 товар"]
    with translation.override("en"):
        assert products_count(1) == "1 product" and products_count(3) == "3 products"
    with translation.override("uz"):
        assert products_count(3) == "3 ta mahsulot"


def test_region_names_in_english(db):
    from core.regions import region_label
    assert region_label("toshkent", "en") == "Tashkent"


def test_every_seed_category_has_english(db):
    from catalog.seed_data import seed_catalog_if_empty
    seed_catalog_if_empty()
    missing = [c.name_uz for c in Category.objects.filter(name_en="")]
    assert not missing
    assert not Product.objects.filter(description_en="").exists()
    assert len(CATEGORIES_EN) >= Category.objects.count()
