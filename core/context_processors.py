from django.utils.functional import SimpleLazyObject

from cart.services import cart_count
from customers.session import get_current_customer
from catalog.models import Category
from pages.models import SiteSettings

from .i18n import current_lang


def site_context(request):
    return {
        "settings_obj": SimpleLazyObject(SiteSettings.load),
        "lang": current_lang(),
        "cart_count": SimpleLazyObject(lambda: cart_count(request)),
        "nav_categories": SimpleLazyObject(lambda: list(Category.objects.visible())),
        "current_customer": SimpleLazyObject(lambda: get_current_customer(request)),
    }
