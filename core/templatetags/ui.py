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
