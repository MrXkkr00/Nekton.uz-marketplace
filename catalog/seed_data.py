"""One-time initial catalog load from the bot's Excel files (catalog/seed/).

Runs after `migrate` (post_migrate signal) and only while the catalog has no products, so admin edits
are never overwritten. Afterwards products are managed only in the admin panel.
"""
import logging
from pathlib import Path

from .defaults import default_color, default_label  # noqa: F401  (re-exported for callers/tests)

log = logging.getLogger(__name__)
SEED_DIR = Path(__file__).resolve().parent / "seed"
SEED_UZ = SEED_DIR / "Tavarlar.xlsx"
SEED_RU = SEED_DIR / "Tavarlar_rus.xlsx"


def seed_catalog_if_empty(uz_file=SEED_UZ, ru_file=SEED_RU):
    from importer.excel import run_import

    from .models import Product

    if Product.objects.exists():
        return None
    report = run_import(uz_file, ru_file, dry_run=False)
    if report.ok:
        from .models import Category
        from .translations_en import fill_english
        fill_english(Category, Product)
        log.info("Catalog seeded: %s categories, %s products", report.categories_created, report.products_created)
    else:
        log.error("Catalog seed failed: %s", report.errors)
    return report


def seed_on_migrate(sender, **kwargs):
    from django.conf import settings

    if getattr(settings, "CATALOG_SEED_ON_MIGRATE", True):
        seed_catalog_if_empty()
