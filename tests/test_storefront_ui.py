import pytest

from tests.test_catalog_views import catalog  # noqa: F401  (fixture)


def test_catalog_index_lists_categories(client, catalog):  # noqa: F811
    html = client.get("/catalog/").content.decode()
    assert "Tullov uchun" in html and "Stress" in html and "Yashirin guruh" not in html


def test_home_lists_each_product_once_in_grid(client, catalog):  # noqa: F811
    html = client.get("/").content.decode()
    assert html.count('class="card-name"') == 1


def test_card_one_tap_add_when_single_size(client, category_factory, product_factory):
    p = product_factory(name="Nekton Q", variants=[("35g", "5")], categories=[category_factory()])
    html = client.get("/").content.decode()
    assert "data-add-to-cart" in html and f'value="{p.variants.first().pk}"' in html


def test_card_links_to_product_when_several_sizes(client, catalog):  # noqa: F811
    catalog["msa"].variants.update(is_available=True)
    html = client.get("/").content.decode()
    assert "Hajmni tanlash" in html


@pytest.mark.parametrize("sort,first", [("cheap", "Nekton A"), ("expensive", "Nekton B"), ("name", "Nekton A")])
def test_category_sorting(client, category_factory, product_factory, sort, first):
    c = category_factory("Hammasi")
    product_factory(name="Nekton B", variants=[("40g", "20")], categories=[c])
    product_factory(name="Nekton A", variants=[("40g", "5")], categories=[c])
    html = client.get(f"/c/{c.slug}/?sort={sort}").content.decode()
    names = [n for n in ("Nekton A", "Nekton B")]
    order = sorted(names, key=lambda n: html.index(f">{n}</a>"))
    assert order[0] == first


def test_product_page_has_buy_box_and_related(client, catalog, product_factory):  # noqa: F811
    product_factory(name="Nekton Bio", categories=[catalog["a"]])
    html = client.get(f"/p/{catalog['msa'].slug}/").content.decode()
    assert 'class="buybox"' in html and 'class="buybar"' in html and "Nekton Bio" in html


def test_cart_badge_reloads_on_change(client, db):
    html = client.get("/").content.decode()
    assert 'hx-trigger="cartChanged from:body"' in html and "js-cart-count" in html


def test_day_night_theme(client, db):
    html = client.get("/").content.decode()
    assert 'data-theme-toggle' in html and 'localStorage.getItem("nk-theme")' in html
    from pathlib import Path
    css = (Path(__file__).resolve().parent.parent / "static/css/app.css").read_text()
    assert "html[data-theme=dark]" in css and "color-scheme: dark" in css
