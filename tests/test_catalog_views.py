import pytest
from django.db import connection
from django.test.utils import CaptureQueriesContext


@pytest.fixture
def catalog(category_factory, product_factory):
    a = category_factory("Tullov uchun", position=1, name_ru="Для линьки")
    b = category_factory("Stress", position=2, name_ru="Стресс")
    hidden_cat = category_factory("Yashirin guruh", position=3, is_active=False)
    msa = product_factory(name="Nekton MSA", variants=[("40g", "6"), ("80g", "10", False)], categories=[a, b],
                          description_uz="Minerallar", description_ru="Минералы для периода линьки")
    hidden = product_factory(name="Nekton Hidden", categories=[a], is_active=False)
    novar = product_factory(name="Nekton NoVariant", variants=[], categories=[a])
    only_hidden_cat = product_factory(name="Nekton Secret", categories=[hidden_cat])
    return {"a": a, "b": b, "msa": msa, "hidden": hidden, "novar": novar, "hidden_cat": hidden_cat}


def test_home_lists_product_under_each_category(client, catalog):
    html = client.get("/").content.decode()
    assert html.count(f'href="/p/{catalog["msa"].slug}/"') >= 2
    assert html.index("Tullov uchun") < html.index("Stress")


def test_hidden_product_and_category_not_shown(client, catalog):
    html = client.get("/").content.decode()
    assert "Nekton Hidden" not in html and "Yashirin guruh" not in html
    assert "Nekton NoVariant" not in html and "Nekton Secret" not in html


def test_card_shows_min_price(client, catalog):
    html = client.get("/").content.decode()
    assert "6 $" in html


def test_home_query_count(client, catalog, django_assert_max_num_queries):
    from pages.models import SiteSettings
    SiteSettings.load()  # created once on first request ever; measure steady state
    with django_assert_max_num_queries(6):
        client.get("/")


def test_category_page(client, catalog):
    r = client.get(f"/c/{catalog['b'].slug}/")
    assert r.status_code == 200 and "Nekton MSA" in r.content.decode()
    assert client.get(f"/c/{catalog['hidden_cat'].slug}/").status_code == 404


def test_product_page_marks_unavailable_variant(client, catalog):
    html = client.get(f"/p/{catalog['msa'].slug}/").content.decode()
    assert "Mavjud emas" in html
    assert 'data-size="80g" disabled' in html
    assert "<title>Nekton MSA" in html and 'content="Minerallar' in html


def test_product_page_ru(client, catalog):
    client.cookies["django_language"] = "ru"
    html = client.get(f"/p/{catalog['msa'].slug}/").content.decode()
    assert "Нет в наличии" in html and "Минералы" in html


def test_inactive_product_404(client, catalog):
    assert client.get(f"/p/{catalog['hidden'].slug}/").status_code == 404
    assert client.get(f"/p/{catalog['novar'].slug}/").status_code == 404


def test_search_ru(client, catalog):
    client.cookies["django_language"] = "ru"
    assert "Nekton MSA" in client.get("/search/?q=линьки").content.decode()


def test_search_uz_case_insensitive(client, catalog):
    assert "Nekton MSA" in client.get("/search/?q=msa").content.decode()


def test_search_short_query_empty(client, catalog):
    html = client.get("/search/?q=n").content.decode()
    assert "Nekton MSA" not in html and "Kamida 2 ta harf" in html


def test_search_excludes_hidden(client, catalog):
    assert "Nekton Hidden" not in client.get("/search/?q=hidden").content.decode()


def test_sitemap_has_products(client, catalog):
    xml = client.get("/sitemap.xml").content.decode()
    assert f"/p/{catalog['msa'].slug}/" in xml and f"/c/{catalog['a'].slug}/" in xml
    assert catalog["hidden"].slug not in xml
