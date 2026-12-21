import os

os.environ.setdefault("DJANGO_SECRET_KEY", "test-only-secret-key")
os.environ.setdefault("ENV_FILE", "/nonexistent/.env")
os.environ.setdefault("DEBUG", "1")  # dev-style settings (no SSL redirect); pytest-django still runs with DEBUG=False

from .settings import *  # noqa: E402,F401,F403

CATALOG_SEED_ON_MIGRATE = False

STORAGES = {**STORAGES, "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}}  # noqa: F405
