from playwright.sync_api import Page


class BasePage:
    """Shared plumbing for every page object."""

    def __init__(self, page: Page):
        self.page = page

    def by_test_id(self, test_id: str):
        # saucedemo tags elements with data-test, not the Playwright default data-testid
        return self.page.locator(f"[data-test='{test_id}']")
