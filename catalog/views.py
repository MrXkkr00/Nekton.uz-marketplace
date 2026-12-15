from django.db.models import Exists, OuterRef, Prefetch, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, render

from .models import Category, Product, ProductVariant

MIN_QUERY = 2


def storefront_products():
    """Active products that have at least one variant, with variants and images prefetched."""
    return (
        Product.objects.visible()
        .filter(Exists(ProductVariant.objects.filter(product=OuterRef("pk"))))
        .prefetch_related("variants", "images")
    )


def visible_categories():
    return Category.objects.visible().prefetch_related(
        Prefetch("products", queryset=storefront_products(), to_attr="shop_products")
    )


def home(request):
    categories = [c for c in visible_categories() if c.shop_products]
    return render(request, "catalog/home.html", {"categories": categories})


def category(request, slug):
    cats = list(Category.objects.visible())
    current = next((c for c in cats if c.slug == slug), None)
    if current is None:
        raise Http404
    products = storefront_products().filter(categories=current)
    return render(request, "catalog/category.html", {"categories": cats, "current": current, "products": products})


def product(request, slug):
    obj = get_object_or_404(storefront_products(), slug=slug)
    return render(request, "catalog/product.html", {
        "product": obj,
        "variants": list(obj.variants.all()),
        "images": list(obj.images.all()),
        "product_categories": obj.categories.filter(is_active=True),
    })


def search(request):
    q = (request.GET.get("q") or "").strip()
    products, too_short = [], len(q) < MIN_QUERY
    if not too_short:
        products = storefront_products().filter(
            Q(name_uz__icontains=q) | Q(name_ru__icontains=q)
            | Q(description_uz__icontains=q) | Q(description_ru__icontains=q)
        ).distinct()
    return render(request, "catalog/search.html", {"q": q, "products": products, "too_short": too_short})
