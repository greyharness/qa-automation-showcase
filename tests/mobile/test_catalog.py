"""Android tests against Sauce Labs' public demo app, run on an emulator in CI.
This is the closest thing to my day job I can put in public."""
import pytest

pytest.importorskip("appium")
from appium.webdriver.common.appiumby import AppiumBy  # noqa: E402
from selenium.webdriver.support import expected_conditions as EC  # noqa: E402
from selenium.webdriver.support.ui import WebDriverWait  # noqa: E402

from tests.mobile.conftest import APP_PACKAGE  # noqa: E402

pytestmark = pytest.mark.mobile


def rid(name):
    return f"{APP_PACKAGE}:id/{name}"


def wait_for(driver, name, timeout=20):
    return WebDriverWait(driver, timeout).until(EC.presence_of_element_located((AppiumBy.ID, rid(name))))


def all_by_id(driver, name):
    return driver.find_elements(AppiumBy.ID, rid(name))


def scroll_to(driver, name):
    # buttons below the fold on a small emulator screen aren't in the tree until scrolled to
    return driver.find_element(
        AppiumBy.ANDROID_UIAUTOMATOR,
        'new UiScrollable(new UiSelector().scrollable(true))'
        f'.scrollIntoView(new UiSelector().resourceId("{rid(name)}"))',
    )


def open_first_product(driver):
    wait_for(driver, "titleTV")
    title = all_by_id(driver, "titleTV")[0].text
    price = all_by_id(driver, "priceTV")[0].text
    all_by_id(driver, "productIV")[0].click()
    # the catalog also has a productTV, so wait for something only the detail screen has.
    # (first try waited for the add-to-cart row, but on the CI emulator it's below the fold)
    wait_for(driver, "colorRV")
    return title, price


def test_catalog_lists_products(driver):
    assert wait_for(driver, "productTV").text == "Products"
    wait_for(driver, "titleTV")
    titles = [t.text for t in all_by_id(driver, "titleTV")]
    prices = [p.text for p in all_by_id(driver, "priceTV")]
    assert titles, "no products on screen"
    assert len(titles) == len(prices)
    assert all(p.startswith("$") for p in prices)


def test_product_detail_matches_catalog(driver):
    title, price = open_first_product(driver)
    assert wait_for(driver, "productTV").text == title
    assert wait_for(driver, "priceTV").text == price


def test_add_to_cart_updates_badge_and_cart(driver):
    title, _ = open_first_product(driver)
    scroll_to(driver, "cartBt").click()
    assert wait_for(driver, "cartTV").text == "1"

    wait_for(driver, "cartRL").click()
    WebDriverWait(driver, 20).until(EC.text_to_be_present_in_element((AppiumBy.ID, rid("productTV")), "Cart"))
    assert [t.text for t in all_by_id(driver, "titleTV")] == [title]


def test_remove_from_cart_empties_it(driver):
    open_first_product(driver)
    scroll_to(driver, "cartBt").click()
    wait_for(driver, "cartRL").click()
    scroll_to(driver, "removeBt").click()
    assert wait_for(driver, "noItemTitleTV").is_displayed()
