import pytest
from playwright.sync_api import expect

from pages.checkout_page import CartPage, CheckoutPage

pytestmark = pytest.mark.ui


def test_sort_price_low_to_high(inventory):
    inventory.sort_by("lohi")
    prices = inventory.item_prices()
    assert prices == sorted(prices)


def test_sort_name_z_to_a(inventory):
    inventory.sort_by("za")
    names = inventory.item_names()
    assert names == sorted(names, reverse=True)


def test_cart_badge_tracks_add_and_remove(inventory):
    inventory.add_to_cart("sauce-labs-backpack")
    inventory.add_to_cart("sauce-labs-bike-light")
    expect(inventory.cart_badge).to_have_text("2")
    inventory.remove_from_cart("sauce-labs-backpack")
    expect(inventory.cart_badge).to_have_text("1")


@pytest.mark.smoke
def test_checkout_end_to_end(inventory, page):
    inventory.add_to_cart("sauce-labs-backpack")
    inventory.add_to_cart("sauce-labs-bike-light")
    inventory.open_cart()

    cart = CartPage(page)
    assert sorted(cart.item_names()) == ["Sauce Labs Backpack", "Sauce Labs Bike Light"]
    cart.checkout()

    checkout = CheckoutPage(page)
    checkout.fill_details("Test", "User", "8001")
    assert checkout.item_total() == pytest.approx(29.99 + 9.99)
    checkout.finish()
    expect(checkout.complete_header).to_have_text("Thank you for your order!")


def test_checkout_requires_postcode(inventory, page):
    inventory.add_to_cart("sauce-labs-onesie")
    inventory.open_cart()
    CartPage(page).checkout()
    checkout = CheckoutPage(page)
    checkout.fill_details("Test", "User", "")
    expect(checkout.error).to_contain_text("Postal Code is required")
