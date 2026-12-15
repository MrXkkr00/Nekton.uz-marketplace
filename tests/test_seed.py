from django.test import Client

from catalog.models import Category, Product
from catalog.seed_data import default_color, default_label, seed_catalog_if_empty


def test_seed_on_empty_db(db):
    report = seed_catalog_if_empty()
    assert report is not None and report.ok
    assert Product.objects.count() == 18 and Category.objects.count() == 32
    msa = Product.objects.get(import_key="msa")
    assert (msa.color, msa.short_label) == ("#3E9E57", "MSA")
    assert Product.objects.get(import_key="calcium plus").short_label == "C+"
    assert not Product.objects.filter(color="").exists() and not Product.objects.filter(short_label="").exists()


def test_seed_skips_when_catalog_has_products(db, product_factory):
    p = product_factory(name="Admin edited")
    assert seed_catalog_if_empty() is None
    assert Product.objects.count() == 1 and Product.objects.get().name_uz == "Admin edited"


def test_new_product_gets_defaults(db, product_factory):
    p = product_factory(name="Nekton Super Mix")
    assert p.short_label == "SM"
    assert p.color == default_color("Nekton Super Mix") and p.color.startswith("#") and len(p.color) == 7


def test_default_label_rules():
    assert default_label("Nekton Biotin") == "Bi"
    assert default_label("Nekton MSA") == "MSA"
    assert default_label("Nekton Q") == "Q"
    assert default_label("Nekton Pre-Vital+") == "PV"
    assert default_label("Nekton Super Mix Extra Plus") == "SME"


def test_admin_values_kept(db, product_factory):
    from catalog.models import Product as P
    p = P.objects.create(name_uz="Nekton X", color="#123456", short_label="XX")
    assert (p.color, p.short_label) == ("#123456", "XX")


def test_admin_import_page_removed(admin_client):
    assert admin_client.get("/admin/import/").status_code == 404


def test_admin_export_kept(admin_client, product_factory, category_factory):
    product_factory(categories=[category_factory()])
    r = admin_client.get("/admin/export/ru/")
    assert r.status_code == 200 and r["Content-Type"].startswith("application/vnd.openxmlformats")


def test_card_without_image_shows_jar(client, product_factory, category_factory):
    product_factory(name="Nekton MSA", categories=[category_factory()])
    html = client.get("/").content.decode()
    assert "<svg" in html and 'class="jar' in html and ">MSA<" in html


def test_card_with_image_shows_img(client, product_factory, category_factory):
    from catalog.models import ProductImage
    from tests.conftest import make_png
    p = product_factory(name="Nekton MSA", categories=[category_factory()])
    ProductImage.objects.create(product=p, image=make_png(100, 100))
    html = client.get("/").content.decode()
    assert p.main_image().thumb.url in html and 'class="jar' not in html


def test_empty_description_placeholder(client, product_factory):
    p = product_factory(name="Nekton MSA", description_uz="", description_ru="")
    assert "Ta&#x27;rif tez orada qo&#x27;shiladi" in client.get(f"/p/{p.slug}/").content.decode() or \
        "Ta'rif tez orada qo'shiladi" in client.get(f"/p/{p.slug}/").content.decode()
    c = Client(); c.cookies["django_language"] = "ru"
    assert "Описание скоро появится" in c.get(f"/p/{p.slug}/").content.decode()


def test_ru_page_falls_back_to_uz_description(client, product_factory):
    p = product_factory(name="Nekton MSA", description_uz="Minerallar", description_ru="")
    client.cookies["django_language"] = "ru"
    assert "Minerallar" in client.get(f"/p/{p.slug}/").content.decode()
