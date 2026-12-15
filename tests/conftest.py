import io
from decimal import Decimal

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image


@pytest.fixture(autouse=True)
def tmp_media(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path / "media"
    return settings.MEDIA_ROOT


def make_png(w=3000, h=2000, name="big.png"):
    buf = io.BytesIO()
    Image.new("RGB", (w, h), (200, 30, 30)).save(buf, format="PNG")
    return SimpleUploadedFile(name, buf.getvalue(), content_type="image/png")


@pytest.fixture
def big_png():
    return make_png()


@pytest.fixture
def category_factory(db):
    from catalog.models import Category

    counter = {"n": 0}

    def make(name="Stress", position=None, is_active=True, name_ru=""):
        counter["n"] += 1
        return Category.objects.create(
            name_uz=name, name_ru=name_ru, position=position if position is not None else counter["n"],
            is_active=is_active,
        )

    return make


@pytest.fixture
def product_factory(db):
    from catalog.models import Product, ProductVariant

    def make(name="Nekton MSA", variants=(("500g", "19"),), categories=(), is_active=True,
             name_ru="", description_uz="", description_ru=""):
        p = Product.objects.create(name_uz=name, name_ru=name_ru or name, description_uz=description_uz,
                                   description_ru=description_ru, is_active=is_active)
        for i, v in enumerate(variants):
            size, price, *rest = v
            ProductVariant.objects.create(product=p, size=size, price_usd=Decimal(price),
                                          is_available=rest[0] if rest else True, position=i)
        if categories:
            p.categories.set(categories)
        return p

    return make


def pytest_configure(config):
    from django.conf import settings

    # Test databases start empty; tests seed explicitly via seed_catalog_if_empty().
    settings.CATALOG_SEED_ON_MIGRATE = False
