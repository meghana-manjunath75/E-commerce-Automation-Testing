"""Page Object for a Morrow Market product detail page."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class ProductPage(BasePage):
    """Encapsulates product details and wishlist actions."""

    TITLE = (By.CSS_SELECTOR, "[data-test='product-title']")
    DESCRIPTION = (By.CSS_SELECTOR, "[data-test='product-description']")
    PRICE = (By.CSS_SELECTOR, "[data-test='product-price']")
    WISHLIST_TOGGLE = (By.CSS_SELECTOR, "[data-test='wishlist-toggle']")

    def get_product_name(self) -> str:
        return self.get_text(self.TITLE)

    def get_description(self) -> str:
        return self.get_text(self.DESCRIPTION)

    def save_to_wishlist(self) -> None:
        """Toggle the wishlist and wait for the rendered state to change."""
        was_saved = self.is_saved_to_wishlist()
        self.click(self.WISHLIST_TOGGLE)
        self.wait.until(lambda _: self.is_saved_to_wishlist() != was_saved)

    def is_saved_to_wishlist(self) -> bool:
        return self.wait_for_visible(self.WISHLIST_TOGGLE).get_attribute("aria-pressed") == "true"
