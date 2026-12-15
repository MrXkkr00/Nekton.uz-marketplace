from django.contrib.sitemaps import Sitemap

from .models import Category
from .views import storefront_products


class CategorySitemap(Sitemap):
    changefreq = "weekly"

    def items(self):
        return Category.objects.visible()

    def location(self, obj):
        return f"/c/{obj.slug}/"


class ProductSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return storefront_products()

    def location(self, obj):
        return f"/p/{obj.slug}/"


sitemaps = {"categories": CategorySitemap, "products": ProductSitemap}
