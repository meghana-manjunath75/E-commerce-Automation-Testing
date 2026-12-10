"""Page Object for the SauceDemo Inventory (Products) page."""

from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage


class InventoryPage(BasePage):
    """Encapsulates product listing, sorting, cart badge, and logout actions."""

    PAGE_HEADING = (By.CSS_SELECTOR, "[data-test='title']")
    INVENTORY_ITEMS = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    ITEM_NAME = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    ITEM_PRICE = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    SORT_DROPDOWN = (By.CSS_SELECTOR, "[data-test='product-sort-container']")
    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")
    CART_LINK = (By.CSS_SELECTOR, "[data-test='shopping-cart-link']")
    BURGER_MENU_BUTTON = (By.ID, "react-burger-menu-btn")
    LOGOUT_LINK = (By.ID, "logout_sidebar_link")

    @staticmethod
    def _product_slug(product_name: str) -> str:
        return product_name.lower().replace(" ", "-")

    def get_heading(self) -> str:
        """Return the page heading text (e.g., 'Products')."""
        return self.get_text(self.PAGE_HEADING)

    def get_product_count(self) -> int:
        """Return the number of visible products on the inventory page."""
        self.wait.until(EC.presence_of_all_elements_located(self.INVENTORY_ITEMS))
        return len(self.driver.find_elements(*self.INVENTORY_ITEMS))

    def get_product_names(self) -> list[str]:
        """Return all product names in their current display order."""
        self.wait.until(EC.presence_of_all_elements_located(self.ITEM_NAME))
        return [el.text.strip() for el in self.driver.find_elements(*self.ITEM_NAME)]

    def get_product_prices(self) -> list[float]:
        """Return all product prices as floats in their current display order."""
        self.wait.until(EC.presence_of_all_elements_located(self.ITEM_PRICE))
        return [
            float(el.text.strip().replace("$", ""))
            for el in self.driver.find_elements(*self.ITEM_PRICE)
        ]

    def sort_by_visible_text(self, option_text: str) -> None:
        """Select a sort option from the product sort dropdown."""
        dropdown = self.wait_for_visible(self.SORT_DROPDOWN)
        Select(dropdown).select_by_visible_text(option_text)
        self._record_step(f"Sorted products by '{option_text}'")
        self._pause_if_demo()

    def add_product_to_cart(self, product_name: str) -> None:
        """Add a product to the cart by its exact display name."""
        locator = (By.CSS_SELECTOR, f"[data-test='add-to-cart-{self._product_slug(product_name)}']")
        self.click(locator)

    def remove_product_from_inventory(self, product_name: str) -> None:
        """Remove a product from the cart directly on the inventory page."""
        locator = (By.CSS_SELECTOR, f"[data-test='remove-{self._product_slug(product_name)}']")
        self.click(locator)

    def get_cart_badge_count(self) -> int:
        """Return the integer cart badge count, or 0 if no badge is shown."""
        try:
            badge = self.driver.find_element(*self.CART_BADGE)
            return int(badge.text.strip())
        except NoSuchElementException:
            return 0

    def open_cart(self) -> None:
        """Click the shopping cart icon to navigate to the cart page."""
        self.click(self.CART_LINK)
        self.wait.until(EC.url_contains("cart.html"))

    def logout(self) -> None:
        """Open the sidebar menu and click Logout."""
        self.click(self.BURGER_MENU_BUTTON)
        self.click(self.LOGOUT_LINK)
