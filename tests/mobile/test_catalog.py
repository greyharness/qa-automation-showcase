"""Android tests against Sauce Labs' public demo app, run on an emulator in CI.
This is the closest thing to my day job I can put in public."""
import pytest

pytest.importorskip("appium")
from appium.webdriver.common.appiumby import AppiumBy  # noqa: E402

from tests.mobile.conftest import APP_PACKAGE  # noqa: E402

pytestmark = pytest.mark.mobile


def by_id(driver, name):
    return driver.find_element(AppiumBy.ID, f"{APP_PACKAGE}:id/{name}")


def all_by_id(driver, name):
    return driver.find_elements(AppiumBy.ID, f"{APP_PACKAGE}:id/{name}")


def test_catalog_lists_products(driver):
    assert by_id(driver, "productTV").text == "Products"
    titles = [t.text for t in all_by_id(driver, "titleTV")]
    prices = [p.text for p in all_by_id(driver, "priceTV")]
    assert titles, "no products on screen"
    assert len(titles) == len(prices)
    assert all(p.startswith("$") for p in prices)


def test_product_detail_matches_catalog(driver):
    first_title = all_by_id(driver, "titleTV")[0].text
    first_price = all_by_id(driver, "priceTV")[0].text
    all_by_id(driver, "productIV")[0].click()
    assert by_id(driver, "productTV").text == first_title
    assert by_id(driver, "priceTV").text == first_price


def test_add_to_cart_updates_badge_and_cart(driver):
    title = all_by_id(driver, "titleTV")[0].text
    all_by_id(driver, "productIV")[0].click()
    by_id(driver, "cartBt").click()
    assert by_id(driver, "cartTV").text == "1"

    by_id(driver, "cartRL").click()
    assert [t.text for t in all_by_id(driver, "titleTV")] == [title]


def test_remove_from_cart_empties_it(driver):
    all_by_id(driver, "productIV")[0].click()
    by_id(driver, "cartBt").click()
    by_id(driver, "cartRL").click()
    by_id(driver, "removeBt").click()
    assert by_id(driver, "noItemTitleTV").is_displayed()
