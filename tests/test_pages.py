from decimal import Decimal

from core.templatetags.money import usd
from pages.models import SiteSettings


def test_contact_page(client, db):
    html = client.get("/contact/").content.decode()
    assert "+998 99 880 64 46" in html
    assert "https://t.me/Nektonuzadminzakas" in html
    assert 'href="tel:+998998806446"' in html


def test_language_switch_to_ru(client, db):
    client.post("/i18n/setlang/", {"language": "ru", "next": "/contact/"})
    html = client.get("/contact/").content.decode()
    assert "Контакты" in html and 'lang="ru"' in html


def test_default_language_uz(client, db):
    html = client.get("/contact/").content.decode()
    assert "Aloqa" in html and 'lang="uz"' in html


def test_dealers_and_about_text(client, db):
    s = SiteSettings.load()
    s.dealers_text_uz = "Diller bo'ling"
    s.about_text_ru = "О нас текст"
    s.save()
    assert "Diller bo&#x27;ling" in client.get("/dealers/").content.decode()
    client.cookies["django_language"] = "ru"
    assert "О нас текст" in client.get("/about/").content.decode()


def test_settings_singleton(db):
    a, b = SiteSettings.load(), SiteSettings.load()
    assert a.pk == b.pk == 1 and a.telegram_username == "Nektonuzadminzakas"


def test_usd_filter():
    assert usd(Decimal("19.00")) == "19 $"
    assert usd(Decimal("34.2")) == "34.20 $"
    assert usd(None) == ""


def test_base_has_bottom_nav_and_header(client, db):
    html = client.get("/contact/").content.decode()
    assert 'id="bottom-nav"' in html and 'name="q"' in html and 'id="cart-badge"' in html


def test_every_template_string_has_russian():
    import re
    from pathlib import Path

    from core.ui_text import EN, RU

    root = Path(__file__).resolve().parent.parent
    missing = set()
    for f in root.glob("**/templates/**/*.html"):
        if "admin" in f.parts:
            continue
        for s in re.findall(r'{%\s*t\s+"([^"]+)"', f.read_text()):
            if s not in RU:
                missing.add(s)
            if s not in EN:
                missing.add(f"EN: {s}")
    assert not missing, sorted(missing)


def test_every_russian_string_has_english():
    from core.ui_text import EN, RU
    assert not sorted(set(RU) - set(EN))


def test_language_switch_to_en(client, db):
    client.post("/i18n/setlang/", {"language": "en", "next": "/contact/"})
    html = client.get("/contact/").content.decode()
    assert "Contacts" in html and 'lang="en"' in html
