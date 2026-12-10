"""Page Object for the SauceDemo Login page."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPage(BasePage):
    """Encapsulates locators and actions for https://www.saucedemo.com/."""

    USERNAME_INPUT = (By.ID, "user-name")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    LOGIN_LOGO = (By.CLASS_NAME, "login_logo")

    def enter_username(self, username: str) -> None:
        """Enter the username into the login form."""
        self.type_text(self.USERNAME_INPUT, username)

    def enter_password(self, password: str) -> None:
        """Enter the password into the login form."""
        self.type_text(self.PASSWORD_INPUT, password)

    def click_login(self) -> None:
        """Click the Login button."""
        self.click(self.LOGIN_BUTTON)

    def login(self, username: str, password: str) -> None:
        """Perform a full login action with the supplied credentials."""
        self.enter_username(username)
        self.enter_password(password)
        self.click_login()

    def get_error_message(self) -> str:
        """Return the displayed login error text."""
        return self.get_text(self.ERROR_MESSAGE)

    def is_login_button_displayed(self) -> bool:
        """Return True if the login button is visible on the page."""
        return self.is_visible(self.LOGIN_BUTTON)
