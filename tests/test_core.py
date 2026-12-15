from types import SimpleNamespace

from core.i18n import localized
from core.regions import REGIONS, region_label


def test_health(client):
    assert client.get("/health/").content == b"ok"


def test_localized_falls_back_to_uz():
    obj = SimpleNamespace(name_uz="Stress", name_ru="")
    assert localized(obj, "name", "ru") == "Stress"
    obj.name_ru = "Стресс"
    assert localized(obj, "name", "ru") == "Стресс"


def test_localized_uses_active_language():
    from django.utils import translation
    obj = SimpleNamespace(name_uz="Stress", name_ru="Стресс")
    with translation.override("ru"):
        assert localized(obj, "name") == "Стресс"


def test_regions():
    assert len(REGIONS) == 13
    assert region_label("toshkent", "ru") == "Ташкент"
    assert region_label("toshkent", "uz") == "Toshkent"


def test_production_refuses_default_secret_key():
    import os
    import subprocess
    import sys
    env = {**os.environ, "DEBUG": "0", "DJANGO_SECRET_KEY": ""}
    r = subprocess.run([sys.executable, "manage.py", "check"], env=env, capture_output=True, text=True,
                       cwd=os.path.dirname(os.path.dirname(__file__)))
    assert r.returncode != 0 and "DJANGO_SECRET_KEY" in r.stderr
