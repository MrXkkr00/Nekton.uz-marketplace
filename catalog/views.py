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


SORTS = ("popular", "cheap", "expensive", "name")


def sort_products(products, sort: str):
    """Sort in Python: prices come from prefetched variants, so no extra queries."""
    products = list(products)
    if sort in ("cheap", "expensive"):
        priced = [p for p in products if p.min_price() is not None]
        rest = [p for p in products if p.min_price() is None]
        priced.sort(key=lambda p: p.min_price(), reverse=(sort == "expensive"))
        return priced + rest
    if sort == "name":
        return sorted(products, key=lambda p: p.name.lower())
    return products


def _sort_param(request) -> str:
    sort = request.GET.get("sort") or "popular"
    return sort if sort in SORTS else "popular"


def home(request):
    categories = [c for c in visible_categories() if c.shop_products]
    seen, products = set(), []
    for c in categories:
        for p in c.shop_products:
            if p.pk not in seen:
                seen.add(p.pk)
                products.append(p)
    hero = [p for p in products if p.min_price() is not None][:3]
    return render(request, "catalog/home.html", {
        "categories": categories, "products": products, "hero_products": hero,
    })


def catalog_index(request):
    categories = [c for c in visible_categories() if c.shop_products]
    return render(request, "catalog/index.html", {"categories": categories})


def category(request, slug):
    cats = [c for c in visible_categories()]
    current = next((c for c in cats if c.slug == slug), None)
    if current is None:
        raise Http404
    sort = _sort_param(request)
    return render(request, "catalog/category.html", {
        "categories": [c for c in cats if c.shop_products or c.pk == current.pk],
        "current": current,
        "products": sort_products(current.shop_products, sort),
        "sort": sort,
    })


def product(request, slug):
    obj = get_object_or_404(storefront_products(), slug=slug)
    product_categories = list(obj.categories.filter(is_active=True))
    related = []
    if product_categories:
        related = list(
            storefront_products().filter(categories__in=product_categories).exclude(pk=obj.pk).distinct()[:10]
        )
    return render(request, "catalog/product.html", {
        "product": obj,
        "variants": list(obj.variants.all()),
        "images": list(obj.images.all()),
        "product_categories": product_categories,
        "related": related,
    })


def search(request):
    q = (request.GET.get("q") or "").strip()
    products, too_short = [], len(q) < MIN_QUERY
    if not too_short:
        products = storefront_products().filter(
            Q(name_uz__icontains=q) | Q(name_ru__icontains=q)
            | Q(name_en__icontains=q)
            | Q(description_uz__icontains=q) | Q(description_ru__icontains=q) | Q(description_en__icontains=q)
        ).distinct()
    sort = _sort_param(request)
    return render(request, "catalog/search.html", {
        "q": q, "products": sort_products(products, sort), "too_short": too_short, "sort": sort,
    })
