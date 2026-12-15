import io
from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile

from catalog.exports import products_xlsx
from catalog.models import Product
from importer.excel import run_import

FIX = Path(__file__).parent / "fixtures"
URL = "/admin/import/"


def upload(name):
    return SimpleUploadedFile(name, (FIX / name).read_bytes())


def test_non_staff_redirected_to_login(client, django_user_model):
    django_user_model.objects.create_user("u", password="p")
    client.login(username="u", password="p")
    r = client.get(URL)
    assert r.status_code == 302 and "/admin/login/" in r.url


def test_preview_then_confirm(admin_client):
    r = admin_client.post(URL, {"uz_file": upload("tavarlar_uz.xlsx"), "ru_file": upload("tavarlar_ru.xlsx")})
    html = r.content.decode()
    assert r.status_code == 200 and Product.objects.count() == 0
    assert 'data-products-created="3"' in html and 'name="confirm"' in html
    token = r.context["token"]
    admin_client.post(URL, {"confirm": "1", "token": token})
    assert Product.objects.count() == 3


def test_preview_with_errors_has_no_confirm(admin_client):
    r = admin_client.post(URL, {"uz_file": upload("tavarlar_uz.xlsx"), "ru_file": upload("tavarlar_ru_shifted.xlsx")})
    html = r.content.decode()
    assert "mos emas" in html and 'name="confirm"' not in html


def test_confirm_with_unknown_token_rejected(admin_client):
    r = admin_client.post(URL, {"confirm": "1", "token": "../../etc"})
    assert r.status_code == 400 and Product.objects.count() == 0


def test_export_roundtrip(db):
    run_import(FIX / "tavarlar_uz.xlsx", FIX / "tavarlar_ru.xlsx", dry_run=False)
    uz, ru = io.BytesIO(products_xlsx("uz")), io.BytesIO(products_xlsx("ru"))
    r = run_import(uz, ru, dry_run=False)
    assert r.ok, r.errors
    assert (r.products_created, r.variants_created, r.categories_created) == (0, 0, 0)
    assert (r.products_updated, r.variants_updated, r.categories_updated) == (0, 0, 0)


def test_export_download(admin_client, product_factory):
    product_factory()
    r = admin_client.get(URL + "export/ru/")
    assert r.status_code == 200 and r["Content-Type"].startswith("application/vnd.openxmlformats")
