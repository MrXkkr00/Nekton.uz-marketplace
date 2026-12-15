import os
import subprocess
import sys
from pathlib import Path

import pytest

from customers.models import Customer
from tests.tg_helpers import TOKEN, sign_widget

ROOT = Path(__file__).resolve().parent.parent


def run_manage(args, extra_env):
    env = {k: v for k, v in os.environ.items() if k not in ("DEBUG", "DJANGO_SECRET_KEY", "DATABASE_URL")}
    env.update(extra_env)
    env["DJANGO_SETTINGS_MODULE"] = "config.settings"
    return subprocess.run([sys.executable, "manage.py", *args], env=env, capture_output=True, text=True, cwd=ROOT)


def test_manage_py_reads_env_file(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("DEBUG=0\nDJANGO_SECRET_KEY=from-env-file-0123456789\nDATABASE_URL=sqlite:////tmp/x-from-env.sqlite3\n")
    r = run_manage(["shell", "-c", "from django.conf import settings as s; print(s.DEBUG, s.SECRET_KEY, s.DATABASES['default']['NAME'])"],
                   {"ENV_FILE": str(env_file)})
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip().splitlines()[-1].split() == ["False", "from-env-file-0123456789", "/tmp/x-from-env.sqlite3"]


def test_debug_defaults_to_false(tmp_path):
    r = run_manage(["check"], {"ENV_FILE": str(tmp_path / "missing.env")})
    assert r.returncode != 0 and "DJANGO_SECRET_KEY" in r.stderr


@pytest.fixture
def tg(settings, db):
    settings.TELEGRAM_BOT_TOKEN = TOKEN
    settings.TELEGRAM_BOT_USERNAME = "NektorUzbekiston_bot"


def widget_login(client, state=None, next_url=None):
    data = sign_widget({"id": 555, "first_name": "Vali"})
    if state is not None:
        data["state"] = state
    if next_url is not None:
        data["next"] = next_url
    return client.get("/auth/telegram/", data)


def state_from_login_page(client):
    import re
    html = client.get("/login/").content.decode()
    return re.search(r"state=([0-9a-f]+)", html).group(1)


def test_widget_callback_requires_session_state(client, tg):
    r = widget_login(client)
    assert r.status_code == 403 and not Customer.objects.exists()


def test_widget_callback_with_foreign_state_rejected(client, tg):
    r = widget_login(client, state="deadbeef" * 4)
    assert r.status_code == 403


def test_widget_callback_with_state_logs_in(client, tg):
    state = state_from_login_page(client)
    r = widget_login(client, state=state)
    assert r.status_code == 302 and Customer.objects.filter(telegram_id=555).exists()
    assert widget_login(client, state=state).status_code == 403  # single use


@pytest.mark.parametrize("bad", ["/\\evil.com", "//evil.com", "https://evil.com/", "/\\/evil.com"])
def test_no_open_redirect(client, tg, bad):
    state = state_from_login_page(client)
    r = widget_login(client, state=state, next_url=bad)
    assert r.status_code == 302 and r.url == "/profile/"


def test_safe_next_kept(client, tg):
    state = state_from_login_page(client)
    assert widget_login(client, state=state, next_url="/orders/").url == "/orders/"


def test_telegram_script_deferred(client, db):
    html = client.get("/contact/").content.decode()
    assert '<script defer src="https://telegram.org/js/telegram-web-app.js"></script>' in html


def test_telegram_timeout_short(db, settings, requests_mock):
    from decimal import Decimal

    from orders.models import Order
    from orders.telegram import notify_new_order
    settings.TELEGRAM_BOT_TOKEN = TOKEN
    settings.TELEGRAM_GROUP_ID = "-100"
    m = requests_mock.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json={"ok": True})
    o = Order.objects.create(full_name="A", phone="+998901234567", region="toshkent", address="x",
                             subtotal_usd=Decimal(1), total_usd=Decimal(1))
    notify_new_order(o.pk)
    assert m.last_request.timeout == (3, 5)


def test_resend_unnotified_command(db, settings, requests_mock):
    from decimal import Decimal

    from django.core.management import call_command

    from orders.models import Order
    settings.TELEGRAM_BOT_TOKEN = TOKEN
    settings.TELEGRAM_GROUP_ID = "-100"
    requests_mock.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage", json={"ok": True})
    kw = dict(full_name="A", phone="+998901234567", region="toshkent", address="x",
              subtotal_usd=Decimal(1), total_usd=Decimal(1))
    pending = Order.objects.create(**kw)
    cancelled = Order.objects.create(status="cancelled", **kw)
    call_command("resend_unnotified")
    pending.refresh_from_db(); cancelled.refresh_from_db()
    assert pending.telegram_notified and not cancelled.telegram_notified
