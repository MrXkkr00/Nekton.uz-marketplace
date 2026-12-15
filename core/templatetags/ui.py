from django import template

from core.ui_text import t as translate

register = template.Library()


@register.simple_tag
def t(text: str) -> str:
    return translate(text)


@register.filter(name="tr")
def tr_filter(text: str) -> str:
    return translate(str(text))


@register.filter
def loc(obj, field: str) -> str:
    from core.i18n import localized
    return localized(obj, field)


@register.filter
def products_count(n) -> str:
    """"5 ta mahsulot" / "5 товаров" / "5 products" with correct plural forms."""
    from core.i18n import current_lang
    n = int(n or 0)
    lang = current_lang()
    if lang == "ru":
        if n % 10 == 1 and n % 100 != 11:
            word = "товар"
        elif 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
            word = "товара"
        else:
            word = "товаров"
        return f"{n} {word}"
    if lang == "en":
        return f"{n} product" if n == 1 else f"{n} products"
    return f"{n} ta mahsulot"
