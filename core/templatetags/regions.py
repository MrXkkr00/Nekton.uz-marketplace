from django import template

from core.i18n import current_lang
from core.regions import REGIONS, region_label

register = template.Library()


@register.simple_tag
def region_options():
    lang = current_lang()
    return [(code, region_label(code, lang)) for code, _uz, _ru in REGIONS]


@register.filter
def region_name(code: str) -> str:
    return region_label(code, current_lang())
