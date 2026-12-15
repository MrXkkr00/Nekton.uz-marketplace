from django.utils.functional import SimpleLazyObject

from cart.services import cart_count
from pages.models import SiteSettings

from .i18n import current_lang


def site_context(request):
    return {
        "settings_obj": SimpleLazyObject(SiteSettings.load),
        "lang": current_lang(),
        "cart_count": SimpleLazyObject(lambda: cart_count(request)),
        "current_customer": None,
    }
