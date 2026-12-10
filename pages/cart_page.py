"""Page Object for the SauceDemo Shopping Cart page."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    """Encapsulates locators and actions for the shopping cart."""

    PAGE_HEADING = (By.CSS_SELECTOR, "[data-test='title']")
    CART_ITEMS = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    ITEM_NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    ITEM_QUANTITY = (By.CSS_SELECTOR, "[data-test='item-quantity']")
    CHECKOUT_BUTTON = (By.CSS_SELECTOR, "[data-test='checkout']")
    CONTINUE_SHOPPING_BUTTON = (By.CSS_SELECTOR, "[data-test='continue-shopping']")

    @staticmethod
    def _product_slug(product_name: str) -> str:
        return product_name.lower().replace(" ", "-")

    def get_heading(self) -> str:
        """Return the cart page heading text."""
        return self.get_text(self.PAGE_HEADING)

    def get_cart_items_with_quantities(self) -> list[tuple[str, str]]:
        """Return a list of (product_name, quantity) tuples present in the cart."""
        items = self.driver.find_elements(*self.CART_ITEMS)
        result = []
        for item in items:
            name = item.find_element(*self.ITEM_NAME).text.strip()
            qty = item.find_element(*self.ITEM_QUANTITY).text.strip()
            result.append((name, qty))
        return result

    def remove_product(self, product_name: str) -> None:
        """Remove a product from the cart by its display name."""
        locator = (By.CSS_SELECTOR, f"[data-test='remove-{self._product_slug(product_name)}']")
        self.click(locator)

    def proceed_to_checkout(self) -> None:
        """Click the Checkout button."""
        self.click(self.CHECKOUT_BUTTON)
