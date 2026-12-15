"""Page Object for the Morrow Market product collection."""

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
    ITEM_CATEGORY = (By.CSS_SELECTOR, ".product-category")
    EMPTY_STATE = (By.CSS_SELECTOR, ".empty-state")
    SORT_DROPDOWN = (By.CSS_SELECTOR, "[data-test='product-sort-container']")
    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")
    CART_LINK = (By.CSS_SELECTOR, "[data-test='shopping-cart-link']")
    SEARCH_INPUT = (By.ID, "site-search")
    SEARCH_BUTTON = (By.CSS_SELECTOR, ".search-form button[type='submit']")
    CATEGORY_FILTER = (By.CSS_SELECTOR, "[data-test='category-filter']")
    PRICE_FILTER = (By.CSS_SELECTOR, "[data-test='price-filter']")
    FILTER_FORM = (By.CSS_SELECTOR, ".filter-form")
    SHOP_ALL_LINK = (By.CSS_SELECTOR, ".category-nav a[href='/inventory.html']")
    BURGER_MENU_BUTTON = (By.ID, "react-burger-menu-btn")
    LOGOUT_LINK = (By.ID, "logout_sidebar_link")

    @staticmethod
    def _product_slug(product_name: str) -> str:
        return product_name.lower().replace(" ", "-")

    def get_heading(self) -> str:
        """Return the page heading text (e.g., 'Products')."""
        return self.get_text(self.PAGE_HEADING)

    def open_catalogue(self, base_url: str) -> None:
        """Navigate to the complete product catalogue."""
        self.driver.get(base_url.rstrip("/") + "/inventory.html")
        self.wait.until(EC.presence_of_element_located(self.PAGE_HEADING))
        self._record_step("Opened the product catalogue.")
        self._pause_if_demo("navigation_pause_ms")

    def get_product_count(self) -> int:
        """Return the number of visible products on the inventory page."""
        self.wait.until(
            lambda driver: driver.find_elements(*self.INVENTORY_ITEMS)
            or driver.find_elements(*self.EMPTY_STATE)
        )
        return len(self.driver.find_elements(*self.INVENTORY_ITEMS))

    def get_product_names(self) -> list[str]:
        """Return all product names in their current display order."""
        self.get_product_count()
        return [el.text.strip() for el in self.driver.find_elements(*self.ITEM_NAME)]

    def get_product_prices(self) -> list[float]:
        """Return all product prices as floats in their current display order."""
        self.get_product_count()
        return [
            float(el.text.strip().replace("$", ""))
            for el in self.driver.find_elements(*self.ITEM_PRICE)
        ]

    def get_product_categories(self) -> list[str]:
        """Return the displayed category of each product card."""
        self.get_product_count()
        return [el.text.strip() for el in self.driver.find_elements(*self.ITEM_CATEGORY)]

    def is_no_results_displayed(self) -> bool:
        return self.is_visible(self.EMPTY_STATE)

    def sort_by_visible_text(self, option_text: str) -> None:
        """Select a sort option from the product sort dropdown."""
        previous_url = self.driver.current_url
        dropdown = self.wait_for_visible(self.SORT_DROPDOWN)
        Select(dropdown).select_by_visible_text(option_text)
        self._record_step(f"Sorted products by '{option_text}'")
        self._pause_if_demo()
        self.wait.until(lambda driver: driver.current_url != previous_url)
        self.wait.until(EC.presence_of_all_elements_located(self.ITEM_NAME))
        self._pause_if_demo("navigation_pause_ms")

    def search_products(self, query: str) -> None:
        """Search the catalogue using its visible search form."""
        self.type_text(self.SEARCH_INPUT, query)
        self.click(self.SEARCH_BUTTON)
        self.wait.until(EC.url_contains("q="))
        self.get_product_count()

    def filter_by_category(self, category: str) -> None:
        """Apply one category filter from the catalogue filter panel."""
        Select(self.wait_for_visible(self.CATEGORY_FILTER)).select_by_visible_text(category)
        self.click((By.CSS_SELECTOR, ".filter-form button[type='submit']"))
        self.wait.until(lambda driver: "category=" in driver.current_url)
        self.get_product_count()

    def filter_and_sort(
        self,
        category: str,
        max_price: int,
        sort_option: str,
    ) -> None:
        """Apply category and price filters, then sort the resulting collection."""
        Select(self.wait_for_visible(self.CATEGORY_FILTER)).select_by_visible_text(category)
        Select(self.wait_for_visible(self.PRICE_FILTER)).select_by_value(str(max_price))
        self._record_step(f"Selected category '{category}' and maximum price ${max_price}")
        previous_url = self.driver.current_url
        Select(self.wait_for_visible(self.SORT_DROPDOWN)).select_by_visible_text(sort_option)
        self._record_step(f"Sorted filtered products by '{sort_option}'")
        self._pause_if_demo()
        self.wait.until(lambda driver: driver.current_url != previous_url)
        self.wait.until(EC.presence_of_all_elements_located(self.ITEM_NAME))
        self._pause_if_demo("navigation_pause_ms")

    def open_product_details(self, product_name: str) -> None:
        """Open a product's details from its catalogue card."""
        locator = (
            By.XPATH,
            f"//a[@data-test='inventory-item-name' and normalize-space()={self._xpath_literal(product_name)}]",
        )
        self.click(locator)
        self.wait.until(EC.url_contains("/product/"))

    def open_shop_all(self) -> None:
        """Return to the complete catalogue from a storefront page."""
        previous_url = self.driver.current_url
        self.click(self.SHOP_ALL_LINK)
        self.wait.until(
            lambda driver: "/inventory.html" in driver.current_url
            and driver.current_url != previous_url,
            f"Could not navigate from {previous_url} to the complete product catalogue.",
        )
        self.wait.until(EC.presence_of_all_elements_located(self.ITEM_NAME))

    @staticmethod
    def _xpath_literal(value: str) -> str:
        if "'" not in value:
            return f"'{value}'"
        if '"' not in value:
            return f'"{value}"'
        return "concat(" + ', "\'", '.join(f"'{part}'" for part in value.split("'")) + ")"

    def is_product_in_cart(self, product_name: str) -> bool:
        """Return whether a product card currently offers a remove-from-bag action."""
        locator = (
            By.CSS_SELECTOR,
            f"[data-test='remove-{self._product_slug(product_name)}']",
        )
        return bool(self.driver.find_elements(*locator))

    def add_product_to_cart(self, product_name: str) -> None:
        """Add a product to the cart by its exact display name."""
        current_count = self.get_cart_badge_count()
        locator = (By.CSS_SELECTOR, f"[data-test='add-to-cart-{self._product_slug(product_name)}']")
        self.click(locator)
        self.wait.until(lambda _: self.get_cart_badge_count() == current_count + 1)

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
