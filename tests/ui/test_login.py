import pytest
from playwright.sync_api import expect

from conftest import SAUCE_PASSWORD
from pages.inventory_page import InventoryPage

pytestmark = pytest.mark.ui


@pytest.mark.smoke
def test_standard_user_lands_on_products(login_page, page):
    login_page.login("standard_user", SAUCE_PASSWORD)
    expect(InventoryPage(page).title).to_have_text("Products")


def test_locked_out_user_sees_reason(login_page):
    login_page.login("locked_out_user", SAUCE_PASSWORD)
    expect(login_page.error).to_contain_text("this user has been locked out")


@pytest.mark.parametrize(
    "username, password, message",
    [
        ("", SAUCE_PASSWORD, "Username is required"),
        ("standard_user", "", "Password is required"),
        ("standard_user", "wrong", "do not match any user"),
    ],
    ids=["no-username", "no-password", "wrong-password"],
)
def test_invalid_login_is_rejected(login_page, username, password, message):
    login_page.login(username, password)
    expect(login_page.error).to_contain_text(message)


def test_inventory_requires_login(page):
    page.goto("https://www.saucedemo.com/inventory.html")
    expect(page.locator("[data-test='error']")).to_contain_text("only access '/inventory.html' when you are logged in")
