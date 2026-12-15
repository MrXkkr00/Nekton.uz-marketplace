import io
from pathlib import Path


from catalog.exports import products_xlsx
from catalog.models import Product
from importer.excel import run_import

FIX = Path(__file__).parent / "fixtures"


def test_export_roundtrip(db):
    run_import(FIX / "tavarlar_uz.xlsx", FIX / "tavarlar_ru.xlsx", dry_run=False)
    uz, ru = io.BytesIO(products_xlsx("uz")), io.BytesIO(products_xlsx("ru"))
    r = run_import(uz, ru, dry_run=False)
    assert r.ok, r.errors
    assert (r.products_created, r.variants_created, r.categories_created) == (0, 0, 0)
    assert (r.products_updated, r.variants_updated, r.categories_updated) == (0, 0, 0)


def test_export_download(admin_client, product_factory):
    product_factory()
    r = admin_client.get("/admin/export/ru/")
    assert r.status_code == 200 and r["Content-Type"].startswith("application/vnd.openxmlformats")
