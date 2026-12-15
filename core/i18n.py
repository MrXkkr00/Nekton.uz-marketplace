from django.utils.translation import get_language


LANGS = ("uz", "ru", "en")


def current_lang() -> str:
    lang = (get_language() or "uz")[:2]
    return lang if lang in LANGS else "uz"


def localized(obj, field: str, lang: str | None = None) -> str:
    """Return obj.<field>_<lang>, falling back to the Uzbek value when empty."""
    lang = lang or current_lang()
    value = getattr(obj, f"{field}_{lang}", "") or ""
    return value or (getattr(obj, f"{field}_uz", "") or "")
