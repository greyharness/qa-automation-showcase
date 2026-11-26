"""Same checks for every demo user. The broken users are expected to fail
specific checks; those are listed in KNOWN_BUGS and written up in BUGS.md.
If a known bug gets fixed, the xfail turns into an unexpected pass and the
run goes red, so the list can't silently go stale."""
import time

import pytest
from playwright.sync_api import expect

from conftest import SAUCE_PASSWORD
from pages.checkout_page import CartPage, CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

pytestmark = pytest.mark.ui

USERS = ["standard_user", "problem_user", "error_user", "performance_glitch_user", "visual_user"]

# (user, check) -> BUGS.md id
KNOWN_BUGS = {
    ("problem_user", "images"): "B1",
    ("problem_user", "sort"): "B2",
    ("problem_user", "cart"): "B3",
    ("problem_user", "checkout_form"): "B4",
    ("error_user", "sort"): "B5",
    ("error_user", "cart"): "B6",
    ("error_user", "checkout_form"): "B7",
    ("problem_user", "finish"): "B4",  # can't get past the form, so never reaches Finish
    ("error_user", "finish"): "B8",
    ("performance_glitch_user", "login_speed"): "B9",
    ("visual_user", "prices"): "B10",
}

STANDARD_PRICES = {
    "Sauce Labs Backpack": 29.99,
    "Sauce Labs Bike Light": 9.99,
    "Sauce Labs Bolt T-Shirt": 15.99,
    "Sauce Labs Fleece Jacket": 49.99,
    "Sauce Labs Onesie": 7.99,
    "Test.allTheThings() T-Shirt (Red)": 15.99,
}


def cases(check):
    out = []
    for user in USERS:
        bug = KNOWN_BUGS.get((user, check))
        marks = [pytest.mark.xfail(strict=True, reason=f"known bug {bug}, see BUGS.md")] if bug else []
        out.append(pytest.param(user, marks=marks, id=user))
    return out


def login(page, user) -> InventoryPage:
    LoginPage(page).open().login(user, SAUCE_PASSWORD)
    page.wait_for_url("**/inventory.html")
    inv = InventoryPage(page)
    # the list renders after the URL changes; reading early gave partial lists (seen as flaky failures)
    expect(inv.by_test_id("inventory-item")).to_have_count(6, timeout=15_000)  # performance_glitch_user is slow on purpose (B9)
    return inv


@pytest.mark.parametrize("user", cases("login_speed"))
def test_login_is_fast(page, user):
    lp = LoginPage(page).open()
    lp.by_test_id("username").fill(user)
    lp.by_test_id("password").fill(SAUCE_PASSWORD)
    start = time.monotonic()
    lp.by_test_id("login-button").click()
    expect(InventoryPage(page).title).to_have_text("Products", timeout=15_000)
    assert time.monotonic() - start < 2.0


@pytest.mark.parametrize("user", cases("images"))
def test_each_product_has_its_own_image(page, user):
    login(page, user)
    srcs = page.locator(".inventory_item_img img").evaluate_all("els => els.map(e => e.src)")
    assert len(set(srcs)) == len(srcs) == 6


@pytest.mark.parametrize("user", cases("prices"))
def test_prices_match_catalogue(page, user):
    inv = login(page, user)
    shown = dict(zip(inv.item_names(), inv.item_prices()))
    assert shown == STANDARD_PRICES


@pytest.mark.parametrize("user", cases("sort"))
def test_sort_z_to_a(page, user):
    inv = login(page, user)
    page.on("dialog", lambda d: d.dismiss())  # error_user pops an alert instead of sorting
    inv.sort_by("za")
    names = inv.item_names()
    assert names == sorted(names, reverse=True)


@pytest.mark.parametrize("user", cases("cart"))
def test_cart_add_and_remove(page, user):
    inv = login(page, user)
    for slug in ["sauce-labs-backpack", "sauce-labs-bolt-t-shirt", "sauce-labs-onesie"]:
        inv.add_to_cart(slug)
    expect(inv.cart_badge).to_have_text("3", timeout=3_000)
    inv.remove_from_cart("sauce-labs-backpack")
    expect(inv.cart_badge).to_have_text("2", timeout=3_000)


@pytest.mark.parametrize("user", cases("checkout_form"))
def test_checkout_form_keeps_what_was_typed(page, user):
    inv = login(page, user)
    inv.add_to_cart("sauce-labs-bike-light")
    inv.open_cart()
    CartPage(page).checkout()
    co = CheckoutPage(page)
    co.by_test_id("firstName").fill("Ann")
    co.by_test_id("lastName").fill("Lee")
    co.by_test_id("postalCode").fill("8001")
    assert co.by_test_id("firstName").input_value() == "Ann"
    assert co.by_test_id("lastName").input_value() == "Lee"


@pytest.mark.parametrize("user", cases("finish"))
def test_order_can_be_finished(page, user):
    inv = login(page, user)
    inv.add_to_cart("sauce-labs-bike-light")
    inv.open_cart()
    CartPage(page).checkout()
    co = CheckoutPage(page)
    co.fill_details("Ann", "Lee", "8001")
    page.wait_for_url("**/checkout-step-two.html")
    co.finish()
    expect(co.complete_header).to_have_text("Thank you for your order!", timeout=5_000)
