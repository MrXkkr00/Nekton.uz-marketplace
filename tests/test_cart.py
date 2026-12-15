from decimal import Decimal

import pytest

from cart.models import Cart, CartItem
from cart.services import CartError, add_item, merge_carts, set_quantity, summarize


@pytest.fixture
def msa(product_factory):
    return product_factory(name="Nekton MSA", variants=[("40g", "6"), ("80g", "10"), ("180g", "16", False)])


def v(product, size):
    return product.variants.get(size=size)


def add(client, variant, qty=1, htmx=False):
    headers = {"HTTP_HX_REQUEST": "true"} if htmx else {}
    return client.post("/cart/add/", {"variant_id": variant.pk, "quantity": qty}, **headers)


def test_guest_add_kept_in_session(client, msa):
    add(client, v(msa, "40g"), 2)
    html = client.get("/cart/").content.decode()
    assert "Nekton MSA" in html and "12 $" in html


def test_same_variant_twice_sums(client, msa):
    add(client, v(msa, "40g"), 2)
    add(client, v(msa, "40g"), 3)
    assert CartItem.objects.get().quantity == 5


def test_quantity_capped_at_99(db, msa):
    cart = Cart.objects.create(session_key="s")
    add_item(cart, v(msa, "40g").pk, 98)
    add_item(cart, v(msa, "40g").pk, 5)
    assert cart.items.get().quantity == 99


@pytest.mark.parametrize("qty", [0, -1])
def test_bad_quantity_rejected(db, msa, qty):
    cart = Cart.objects.create(session_key="s")
    with pytest.raises(CartError):
        add_item(cart, v(msa, "40g").pk, qty)


def test_unavailable_variant_rejected(client, msa):
    r = add(client, v(msa, "180g"), 1, htmx=True)
    assert r.status_code == 400 and CartItem.objects.count() == 0


def test_hidden_product_rejected(db, product_factory):
    p = product_factory(is_active=False)
    cart = Cart.objects.create(session_key="s")
    with pytest.raises(CartError):
        add_item(cart, p.variants.get().pk, 1)


def test_htmx_add_triggers_cart_changed(client, msa):
    r = add(client, v(msa, "40g"), 1, htmx=True)
    assert r.status_code == 200 and r["HX-Trigger"] == "cartChanged"


def test_set_quantity_zero_deletes(db, msa):
    cart = Cart.objects.create(session_key="s")
    item = add_item(cart, v(msa, "40g").pk, 2)
    set_quantity(cart, item.pk, 0)
    assert not cart.items.exists()


def test_update_view_changes_quantity(client, msa):
    add(client, v(msa, "40g"), 1)
    item = CartItem.objects.get()
    client.post(f"/cart/item/{item.pk}/", {"quantity": 4})
    item.refresh_from_db()
    assert item.quantity == 4


def test_other_session_item_404(client, msa, db):
    other = Cart.objects.create(session_key="other")
    item = add_item(other, v(msa, "40g").pk, 1)
    add(client, v(msa, "80g"), 1)
    assert client.post(f"/cart/item/{item.pk}/", {"quantity": 0}).status_code == 404
    assert CartItem.objects.filter(pk=item.pk).exists()


def test_clear(client, msa):
    add(client, v(msa, "40g"), 1)
    client.post("/cart/clear/")
    assert CartItem.objects.count() == 0


def test_summarize_excludes_unavailable(db, msa):
    cart = Cart.objects.create(session_key="s")
    add_item(cart, v(msa, "40g").pk, 2)
    add_item(cart, v(msa, "80g").pk, 1)
    msa.variants.filter(size="80g").update(is_available=False)
    s = summarize(cart)
    assert s.subtotal == Decimal("12") and s.has_unavailable and s.count == 3
    assert [line.available for line in s.lines] == [True, False]


def test_summarize_uses_current_price(db, msa):
    cart = Cart.objects.create(session_key="s")
    add_item(cart, v(msa, "40g").pk, 2)
    msa.variants.filter(size="40g").update(price_usd=Decimal("7.5"))
    assert summarize(cart).subtotal == Decimal("15.0")


def test_merge_carts(db, msa):
    a, b = Cart.objects.create(session_key="a"), Cart.objects.create(session_key="b")
    add_item(a, v(msa, "40g").pk, 60)
    add_item(a, v(msa, "80g").pk, 1)
    add_item(b, v(msa, "40g").pk, 50)
    merge_carts(a, b)
    assert not Cart.objects.filter(pk=a.pk).exists()
    assert {i.variant.size: i.quantity for i in b.items.all()} == {"40g": 99, "80g": 1}


def test_cart_count_in_header(client, msa):
    add(client, v(msa, "40g"), 3)
    html = client.get("/contact/").content.decode()
    assert 'id="cart-badge"' in html and ">3</span>" in html


def test_empty_cart_page(client, db):
    assert "Savat bo'sh" in client.get("/cart/").content.decode()
