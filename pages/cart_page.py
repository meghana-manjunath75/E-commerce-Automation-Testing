"""Page Object for the Morrow Market shopping bag."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    """Encapsulates locators and actions for the shopping cart."""

    PAGE_HEADING = (By.CSS_SELECTOR, "[data-test='title']")
    CART_ITEMS = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    ITEM_NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    ITEM_QUANTITY = (By.CSS_SELECTOR, "[data-test='item-quantity']")
    ITEM_UNIT_PRICE = (By.CSS_SELECTOR, ".cart-unit-price")
    ITEM_LINE_TOTAL = (By.CSS_SELECTOR, ".cart-line-total")
    CHECKOUT_BUTTON = (By.CSS_SELECTOR, "[data-test='checkout']")
    CONTINUE_SHOPPING_BUTTON = (By.CSS_SELECTOR, "[data-test='continue-shopping']")
    SUBTOTAL = (By.CSS_SELECTOR, "[data-test='cart-subtotal']")
    SHIPPING = (By.CSS_SELECTOR, "[data-test='cart-shipping']")
    TOTAL = (By.CSS_SELECTOR, "[data-test='cart-total']")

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

    def get_cart_prices(self) -> dict[str, tuple[float, float]]:
        """Return each cart product's unit price and displayed line total."""
        prices = {}
        for item in self.driver.find_elements(*self.CART_ITEMS):
            name = item.find_element(*self.ITEM_NAME).text.strip()
            unit = self._read_amount_text(item.find_element(*self.ITEM_UNIT_PRICE).text)
            line = self._read_amount_text(item.find_element(*self.ITEM_LINE_TOTAL).text)
            prices[name] = (unit, line)
        return prices

    def remove_product(self, product_name: str) -> None:
        """Remove a product from the cart by its display name."""
        locator = (By.CSS_SELECTOR, f"[data-test='remove-{self._product_slug(product_name)}']")
        self.click(locator)
        self.wait.until(
            lambda _: not self.driver.find_elements(
                By.CSS_SELECTOR,
                f"[data-test='remove-{self._product_slug(product_name)}']",
            )
        )

    def get_quantity(self, product_name: str) -> int:
        """Return the quantity displayed for a named cart item."""
        for item in self.driver.find_elements(*self.CART_ITEMS):
            name = item.find_element(*self.ITEM_NAME).text.strip()
            if name == product_name:
                return int(item.find_element(*self.ITEM_QUANTITY).text.strip())
        return 0

    def increase_quantity(self, product_name: str) -> None:
        """Increase a cart item's quantity by one and wait for the refreshed cart."""
        previous_quantity = self.get_quantity(product_name)
        locator = (
            By.CSS_SELECTOR,
            f"[data-test='increase-quantity-{self._product_slug(product_name)}']",
        )
        self.click(locator)
        self.wait.until(lambda _: self.get_quantity(product_name) == previous_quantity + 1)

    def get_subtotal(self) -> float:
        """Return the displayed cart subtotal as a numeric amount."""
        return self._read_amount(self.SUBTOTAL)

    def get_shipping(self) -> float:
        """Return the displayed shipping charge, treating complimentary shipping as zero."""
        text = self.get_text(self.SHIPPING)
        return self._read_amount_text(text)

    def get_total(self) -> float:
        """Return the displayed final cart total as a numeric amount."""
        return self._read_amount(self.TOTAL)

    def _read_amount(self, locator: tuple[str, str]) -> float:
        return self._read_amount_text(self.get_text(locator))

    @staticmethod
    def _read_amount_text(text: str) -> float:
        if "complimentary" in text.casefold():
            return 0.0
        return float(text.replace("$", "").replace(",", "").replace("−", "").strip())

    def proceed_to_checkout(self) -> None:
        """Click the Checkout button."""
        self.click(self.CHECKOUT_BUTTON)
