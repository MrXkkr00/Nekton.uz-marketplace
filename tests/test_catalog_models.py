from decimal import Decimal

from PIL import Image

from catalog.models import Category, ProductImage
from tests.conftest import make_png


def test_min_price_ignores_unavailable(product_factory):
    p = product_factory(variants=[("30g", "7", False), ("150g", "12"), ("500g", "19")])
    assert p.min_price() == Decimal("12")


def test_min_price_none_without_available_variants(product_factory):
    p = product_factory(variants=[("30g", "7", False)])
    assert p.min_price() is None


def test_product_in_two_categories(product_factory, category_factory):
    a, b = category_factory("Stress"), category_factory("Tullov uchun")
    p = product_factory(categories=[a, b])
    assert p in a.products.all() and p in b.products.all()


def test_visible_categories_ordered(category_factory):
    category_factory("B", position=2)
    category_factory("A", position=1)
    category_factory("Hidden", position=0, is_active=False)
    assert [c.name_uz for c in Category.objects.visible()] == ["A", "B"]


def test_slug_unique(product_factory):
    a = product_factory(name="Nekton S")
    b = product_factory(name="Nekton S")
    assert a.slug == "nekton-s" and b.slug == "nekton-s-2"


def test_image_converted_to_webp_and_resized(product_factory, big_png):
    p = product_factory()
    img = ProductImage.objects.create(product=p, image=big_png)
    assert img.image.name.endswith(".webp")
    assert max(Image.open(img.image.path).size) == 1200
    assert max(Image.open(img.thumb.path).size) == 400


def test_single_main_image(product_factory):
    p = product_factory()
    i1 = ProductImage.objects.create(product=p, image=make_png(100, 100, "a.png"), is_main=True)
    i2 = ProductImage.objects.create(product=p, image=make_png(100, 100, "b.png"), is_main=True)
    i1.refresh_from_db()
    assert not i1.is_main and p.main_image() == i2


def test_main_image_falls_back_to_first(product_factory):
    p = product_factory()
    first = ProductImage.objects.create(product=p, image=make_png(100, 100, "a.png"), position=0)
    ProductImage.objects.create(product=p, image=make_png(100, 100, "b.png"), position=1)
    assert p.main_image() == first
