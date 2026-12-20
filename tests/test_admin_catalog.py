from django.contrib.admin import helpers
from django.urls import reverse

from catalog.models import Category, Product


def test_admin_list_pages(admin_client, product_factory, category_factory):
    c = category_factory()
    product_factory(categories=[c])
    for name in ["catalog_category", "catalog_product", "orders_promocode"]:
        assert admin_client.get(reverse(f"admin:{name}_changelist")).status_code == 200
    assert admin_client.get(reverse("admin:catalog_product_add")).status_code == 200


def test_category_list_shows_product_count(admin_client, product_factory, category_factory):
    c = category_factory("Stress")
    product_factory(name="A", categories=[c])
    product_factory(name="B", categories=[c])
    html = admin_client.get(reverse("admin:catalog_category_changelist")).content.decode()
    assert ">2<" in html


def test_duplicate_products(admin_client, product_factory, category_factory):
    c = category_factory()
    p = product_factory(name="Nekton S", variants=[("30g", "7"), ("150g", "15")], categories=[c])
    admin_client.post(reverse("admin:catalog_product_changelist"),
                      {"action": "duplicate_products", helpers.ACTION_CHECKBOX_NAME: [p.pk]})
    copy = Product.objects.exclude(pk=p.pk).get()
    assert copy.name_uz == "Nekton S (nusxa)" and not copy.is_active and copy.import_key is None
    assert copy.slug != p.slug
    assert copy.variants.count() == 2 and list(copy.categories.all()) == [c]


def test_hide_and_show_products(admin_client, product_factory):
    p = product_factory()
    url = reverse("admin:catalog_product_changelist")
    admin_client.post(url, {"action": "hide_products", helpers.ACTION_CHECKBOX_NAME: [p.pk]})
    p.refresh_from_db(); assert not p.is_active
    admin_client.post(url, {"action": "show_products", helpers.ACTION_CHECKBOX_NAME: [p.pk]})
    p.refresh_from_db(); assert p.is_active


def test_add_to_category(admin_client, product_factory, category_factory):
    target = category_factory("Tullov")
    a, b = product_factory(name="A"), product_factory(name="B")
    url = reverse("admin:catalog_product_changelist")
    ids = [a.pk, b.pk]
    r = admin_client.post(url, {"action": "add_to_category", helpers.ACTION_CHECKBOX_NAME: ids})
    assert r.status_code == 200 and "Tullov" in r.content.decode()  # intermediate form
    admin_client.post(url, {"action": "add_to_category", helpers.ACTION_CHECKBOX_NAME: ids,
                            "apply": "1", "category": target.pk})
    assert set(target.products.all()) == {a, b}


def test_product_list_query_count(admin_client, product_factory, category_factory, django_assert_max_num_queries):
    cats = [category_factory(f"C{i}") for i in range(3)]
    for i in range(10):
        product_factory(name=f"P{i}", variants=[("30g", "7"), ("500g", "19")], categories=cats)
    with django_assert_max_num_queries(9):  # +1: sidebar "new orders" badge
        admin_client.get(reverse("admin:catalog_product_changelist"))
