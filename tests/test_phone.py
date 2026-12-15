import pytest

from customers.phone import normalize_phone


@pytest.mark.parametrize("raw,out", [
    ("901234567", "+998901234567"),
    ("+998 (90) 123-45-67", "+998901234567"),
    ("998334030400", "+998334030400"),
    ("966541482945", "+966541482945"),
])
def test_normalize_phone(raw, out):
    assert normalize_phone(raw) == out


@pytest.mark.parametrize("raw", ["12345", "", "abc", "1234567890123456"])
def test_normalize_phone_rejects_garbage(raw):
    with pytest.raises(ValueError):
        normalize_phone(raw)
