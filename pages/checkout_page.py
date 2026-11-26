from pages.base_page import BasePage


class CartPage(BasePage):
    def item_names(self) -> list[str]:
        return self.by_test_id("inventory-item-name").all_inner_texts()

    def checkout(self):
        self.by_test_id("checkout").click()
        self.page.wait_for_url("**/checkout-step-one.html")


class CheckoutPage(BasePage):
    def fill_details(self, first: str, last: str, postcode: str):
        self.by_test_id("firstName").fill(first)
        self.by_test_id("lastName").fill(last)
        self.by_test_id("postalCode").fill(postcode)
        self.by_test_id("continue").click()

    def item_total(self) -> float:
        text = self.by_test_id("subtotal-label").inner_text()  # "Item total: $39.98"
        return float(text.split("$")[1])

    def finish(self):
        self.by_test_id("finish").click()

    @property
    def error(self):
        return self.by_test_id("error")

    @property
    def complete_header(self):
        return self.by_test_id("complete-header")
