from django.utils.functional import SimpleLazyObject

from pages.models import SiteSettings

from .i18n import current_lang


def site_context(request):
    return {
        "settings_obj": SimpleLazyObject(SiteSettings.load),
        "lang": current_lang(),
        "cart_count": 0,
        "current_customer": None,
    }
