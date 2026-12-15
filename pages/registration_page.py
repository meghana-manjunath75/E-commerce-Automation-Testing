"""Page Object for Morrow Market account registration."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class RegistrationPage(BasePage):
    """Encapsulates registration form fields and visible feedback."""

    NAME_INPUT = (By.ID, "name")
    EMAIL_INPUT = (By.ID, "email")
    PASSWORD_INPUT = (By.ID, "register-password")
    CONFIRM_PASSWORD_INPUT = (By.ID, "confirm_password")
    SUBMIT_BUTTON = (By.CSS_SELECTOR, "form.auth-form button[type='submit']")
    SUCCESS_MESSAGE = (By.CSS_SELECTOR, "[data-test='success-message']")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    BACK_TO_STORE = (By.CSS_SELECTOR, ".back-link[href='/']")
    FORM = (By.CSS_SELECTOR, "form.auth-form")

    def open(self, base_url: str) -> None:
        self.driver.get(f"{base_url.rstrip('/')}/register")
        self.wait.until(lambda driver: driver.current_url.endswith("/register"))
        self._record_step("Opened the customer registration page.")
        self._pause_if_demo("navigation_pause_ms")

    def required_fields_are_enforced(self) -> bool:
        return bool(
            self.driver.execute_script(
                "return !arguments[0].checkValidity();",
                self.wait_for_visible(self.FORM),
            )
        )

    def form_fields_are_displayed(self) -> bool:
        return all(
            self.is_visible(locator)
            for locator in (
                self.NAME_INPUT,
                self.EMAIL_INPUT,
                self.PASSWORD_INPUT,
                self.CONFIRM_PASSWORD_INPUT,
                self.SUBMIT_BUTTON,
            )
        )

    def email_is_invalid(self, email: str) -> bool:
        field = self.wait_for_visible(self.EMAIL_INPUT)
        field.clear()
        field.send_keys(email)
        is_invalid = not bool(
            self.driver.execute_script("return arguments[0].checkValidity();", field)
        )
        field.clear()
        return is_invalid

    def submit_registration(
        self,
        name: str,
        email: str,
        password: str,
        confirm_password: str,
    ) -> None:
        self.type_text(self.NAME_INPUT, name)
        self.type_text(self.EMAIL_INPUT, email)
        self.type_text(self.PASSWORD_INPUT, password)
        self.type_text(self.CONFIRM_PASSWORD_INPUT, confirm_password)
        self.click(self.SUBMIT_BUTTON)
        self.wait.until(
            lambda driver: driver.find_elements(*self.SUCCESS_MESSAGE)
            or driver.find_elements(*self.ERROR_MESSAGE)
        )

    def register(self, name: str, email: str, password: str, confirm_password: str) -> None:
        self.submit_registration(name, email, password, confirm_password)

    def get_success_message(self) -> str:
        return self.get_text(self.SUCCESS_MESSAGE)

    def get_error_message(self) -> str:
        return self.get_text(self.ERROR_MESSAGE)

    def return_to_store(self) -> None:
        self.click(self.BACK_TO_STORE)
