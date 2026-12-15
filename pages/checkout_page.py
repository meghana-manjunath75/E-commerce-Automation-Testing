"""Page Object for the demo-store checkout steps."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    """Encapsulates locators and actions across all three checkout steps."""

    PAGE_HEADING = (By.CSS_SELECTOR, "[data-test='title']")
    FIRST_NAME_INPUT = (By.CSS_SELECTOR, "[data-test='firstName']")
    LAST_NAME_INPUT = (By.CSS_SELECTOR, "[data-test='lastName']")
    ADDRESS_INPUT = (By.ID, "address")
    POSTAL_CODE_INPUT = (By.CSS_SELECTOR, "[data-test='postalCode']")
    CITY_INPUT = (By.ID, "city")
    EMAIL_INPUT = (By.ID, "email")
    CONTINUE_BUTTON = (By.CSS_SELECTOR, "[data-test='continue']")
    FINISH_BUTTON = (By.CSS_SELECTOR, "[data-test='finish']")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    COMPLETE_HEADER = (By.CSS_SELECTOR, "[data-test='complete-header']")
    COMPLETE_TEXT = (By.CSS_SELECTOR, "[data-test='complete-text']")
    SUMMARY_ITEMS = (By.CSS_SELECTOR, ".mini-order-item")
    DELIVERY_NAME = (By.CSS_SELECTOR, ".checkout-form-panel h2")
    DELIVERY_PARAGRAPHS = (By.CSS_SELECTOR, ".checkout-form-panel > p")
    ORDER_TOTAL = (By.CSS_SELECTOR, ".order-summary .summary-total strong")

    def get_heading(self) -> str:
        """Return the current checkout step heading text."""
        return self.get_text(self.PAGE_HEADING)

    def fill_customer_information(
        self,
        first_name: str,
        last_name: str,
        postal_code: str,
        address: str = "",
        city: str = "",
        email: str = "",
    ) -> None:
        """Populate customer information fields on Checkout Step One."""
        self.type_text(self.FIRST_NAME_INPUT, first_name)
        self.type_text(self.LAST_NAME_INPUT, last_name)
        self.type_text(self.ADDRESS_INPUT, address)
        self.type_text(self.POSTAL_CODE_INPUT, postal_code)
        self.type_text(self.CITY_INPUT, city)
        self.type_text(self.EMAIL_INPUT, email)

    def click_continue(self) -> None:
        """Click Continue to advance from Step One to Overview."""
        self.click(self.CONTINUE_BUTTON)

    def click_finish(self) -> None:
        """Click Finish on Checkout Overview to complete the order."""
        self.click(self.FINISH_BUTTON)

    def get_error_message(self) -> str:
        """Return the validation error message on Checkout Step One."""
        return self.get_text(self.ERROR_MESSAGE)

    def get_order_confirmation_heading(self) -> str:
        """Return the order completion header text."""
        return self.get_text(self.COMPLETE_HEADER)

    def get_order_confirmation_message(self) -> str:
        """Return the order completion body text."""
        return self.get_text(self.COMPLETE_TEXT)

    def get_summary_items(self) -> list[tuple[str, str]]:
        """Return product names and quantities in the checkout summary."""
        items = []
        for item in self.driver.find_elements(*self.SUMMARY_ITEMS):
            label = item.find_element(By.CSS_SELECTOR, "span")
            quantity = label.find_element(By.CSS_SELECTOR, "small").text.strip().lstrip("×").strip()
            name = label.text.rsplit("×", 1)[0].strip()
            items.append((name, quantity))
        return items

    def get_summary_prices(self) -> dict[str, float]:
        """Return the displayed line total for each checkout summary product."""
        prices = {}
        for item in self.driver.find_elements(*self.SUMMARY_ITEMS):
            label = item.find_element(By.CSS_SELECTOR, "span")
            name = label.text.rsplit("×", 1)[0].strip()
            amount = item.find_element(By.CSS_SELECTOR, "strong").text
            prices[name] = float(amount.replace("$", "").replace(",", ""))
        return prices

    def get_customer_information(self) -> dict[str, str]:
        """Read the values currently entered in the checkout information form."""
        return {
            "first_name": self.wait_for_visible(self.FIRST_NAME_INPUT).get_attribute("value"),
            "last_name": self.wait_for_visible(self.LAST_NAME_INPUT).get_attribute("value"),
            "address": self.wait_for_visible(self.ADDRESS_INPUT).get_attribute("value"),
            "postal_code": self.wait_for_visible(self.POSTAL_CODE_INPUT).get_attribute("value"),
            "city": self.wait_for_visible(self.CITY_INPUT).get_attribute("value"),
            "email": self.wait_for_visible(self.EMAIL_INPUT).get_attribute("value"),
        }

    def get_delivery_details(self) -> tuple[str, str, str, str, str, str]:
        """Return the displayed customer name, address, city/postcode, and email."""
        panel = self.driver.find_element(By.CSS_SELECTOR, ".checkout-form-panel")
        name = panel.find_element(By.CSS_SELECTOR, "h2").text.strip()
        paragraphs = [
            item.text.strip()
            for item in panel.find_elements(By.CSS_SELECTOR, ":scope > p:not(.eyebrow)")
        ]
        return (
            *name.split(" ", 1),
            paragraphs[0],
            paragraphs[1].rsplit(" ", 1)[0],
            paragraphs[1].rsplit(" ", 1)[-1],
            paragraphs[2],
        )

    def get_order_total(self) -> float:
        return float(self.get_text(self.ORDER_TOTAL).replace("$", "").replace(",", ""))

    def has_delivery_date_field(self) -> bool:
        return bool(
            self.driver.find_elements(
                By.CSS_SELECTOR,
                "input[type='date'], input[name*='delivery_date'], select[name*='delivery_date']",
            )
        )
