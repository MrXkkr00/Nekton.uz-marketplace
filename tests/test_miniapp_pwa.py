import json

from django.core.management import call_command

from tests.tg_helpers import TOKEN


def test_manifest(client, db):
    r = client.get("/manifest.webmanifest")
    data = json.loads(r.content)
    assert r["Content-Type"].startswith("application/manifest+json")
    assert data["name"] == "Nekton.uz" and data["start_url"] == "/" and data["display"] == "standalone"
    assert {i["sizes"] for i in data["icons"]} == {"192x192", "512x512"}


def test_service_worker(client, db):
    r = client.get("/sw.js")
    assert r["Content-Type"].startswith("application/javascript")
    assert r["Service-Worker-Allowed"] == "/"
    body = r.content.decode()
    assert "/static/" in body and "checkout" in body


def test_base_links(client, db):
    html = client.get("/contact/").content.decode()
    assert 'rel="manifest" href="/manifest.webmanifest"' in html
    assert "telegram-web-app.js" in html and "js/tg.js" in html


def test_site_can_be_framed_by_telegram_web(client, db):
    r = client.get("/contact/")
    assert "X-Frame-Options" not in r
    assert "frame-ancestors 'self' https://web.telegram.org" in r["Content-Security-Policy"]


def test_admin_still_not_frameable(admin_client):
    assert admin_client.get("/admin/")["X-Frame-Options"] == "DENY"


def test_icons_exist():
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent / "static" / "icons"
    assert (root / "icon-192.png").exists() and (root / "icon-512.png").exists()


def test_set_menu_button(settings, requests_mock):
    settings.TELEGRAM_BOT_TOKEN = TOKEN
    m = requests_mock.post(f"https://api.telegram.org/bot{TOKEN}/setChatMenuButton", json={"ok": True})
    call_command("set_menu_button", "--url", "https://nekton.uz/")
    body = m.last_request.json()
    assert body["menu_button"] == {"type": "web_app", "text": "Do'kon", "web_app": {"url": "https://nekton.uz/"}}
