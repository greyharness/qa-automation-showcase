from pages.base_page import BasePage


class InventoryPage(BasePage):
    @property
    def title(self):
        return self.by_test_id("title")

    @property
    def cart_badge(self):
        return self.by_test_id("shopping-cart-badge")

    def item_names(self) -> list[str]:
        return self.by_test_id("inventory-item-name").all_inner_texts()

    def item_prices(self) -> list[float]:
        texts = self.by_test_id("inventory-item-price").all_inner_texts()
        return [float(t.replace("$", "")) for t in texts]

    def sort_by(self, option: str):
        # options: az, za, lohi, hilo
        self.by_test_id("product-sort-container").select_option(option)

    def add_to_cart(self, slug: str):
        self.by_test_id(f"add-to-cart-{slug}").click()

    def remove_from_cart(self, slug: str):
        self.by_test_id(f"remove-{slug}").click()

    def open_cart(self):
        self.by_test_id("shopping-cart-link").click()
        # wait for the navigation, or the next read can still see this page's items
        self.page.wait_for_url("**/cart.html")
