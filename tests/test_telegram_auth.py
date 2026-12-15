import time

import pytest

from customers.telegram_auth import InvalidTelegramData, verify_login_widget, verify_webapp_init_data
from tests.tg_helpers import TOKEN, sign_webapp, sign_widget

USER = {"id": 777, "first_name": "Ali", "last_name": "Valiyev", "username": "ali_v", "language_code": "ru"}


def test_webapp_valid():
    assert verify_webapp_init_data(sign_webapp(USER), TOKEN)["id"] == 777


def test_webapp_tampered_hash():
    data = sign_webapp(USER)
    bad = data[:-1] + ("0" if data[-1] != "0" else "1")
    with pytest.raises(InvalidTelegramData):
        verify_webapp_init_data(bad, TOKEN)


def test_webapp_tampered_user():
    data = sign_webapp(USER).replace("777", "778")
    with pytest.raises(InvalidTelegramData):
        verify_webapp_init_data(data, TOKEN)


def test_webapp_wrong_token():
    with pytest.raises(InvalidTelegramData):
        verify_webapp_init_data(sign_webapp(USER), "999:other")


def test_webapp_expired():
    old = int(time.time()) - 2 * 86400
    with pytest.raises(InvalidTelegramData):
        verify_webapp_init_data(sign_webapp(USER, auth_date=old), TOKEN)


@pytest.mark.parametrize("raw", ["", "garbage", "hash=abc"])
def test_webapp_garbage(raw):
    with pytest.raises(InvalidTelegramData):
        verify_webapp_init_data(raw, TOKEN)


def test_webapp_empty_token_rejected():
    with pytest.raises(InvalidTelegramData):
        verify_webapp_init_data(sign_webapp(USER, token=""), "")


def test_widget_valid_and_tampered():
    data = sign_widget({"id": 777, "first_name": "Ali", "username": "ali_v"})
    assert verify_login_widget(dict(data), TOKEN)["id"] == 777
    data["first_name"] = "Eve"
    with pytest.raises(InvalidTelegramData):
        verify_login_widget(data, TOKEN)


def test_widget_expired():
    data = sign_widget({"id": 1, "first_name": "A"}, auth_date=int(time.time()) - 3 * 86400)
    with pytest.raises(InvalidTelegramData):
        verify_login_widget(data, TOKEN)
