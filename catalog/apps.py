from django.apps import AppConfig
from django.db.models.signals import post_migrate


class CatalogConfig(AppConfig):
    name = "catalog"
    verbose_name = "Katalog"

    def ready(self):
        from .seed_data import seed_on_migrate

        post_migrate.connect(seed_on_migrate, sender=self, dispatch_uid="catalog_seed")
