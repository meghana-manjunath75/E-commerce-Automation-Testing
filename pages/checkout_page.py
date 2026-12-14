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
