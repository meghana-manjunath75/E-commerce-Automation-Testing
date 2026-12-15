"""Page Object for the Morrow Market demo-store sign-in page."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class LoginPage(BasePage):
    """Encapsulates stable sign-in locators and actions for the local storefront."""

    USERNAME_INPUT = (By.ID, "user-name")
    PASSWORD_INPUT = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    LOGIN_LOGO = (By.CLASS_NAME, "login_logo")
    HOME_ACCOUNT_LINK = (By.CSS_SELECTOR, ".account-link")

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

    def open(self, url: str) -> None:
        """Navigate directly to the sign-in form."""
        self.driver.get(url)
        self.wait.until(lambda driver: driver.find_elements(*self.LOGIN_BUTTON))

    def open_from_homepage(self) -> None:
        """Open sign-in from the storefront homepage account link."""
        self.click(self.HOME_ACCOUNT_LINK)
        self.wait.until(lambda driver: "/login" in driver.current_url)

    def get_error_message(self) -> str:
        """Return the displayed login error text."""
        return self.get_text(self.ERROR_MESSAGE)

    def is_login_button_displayed(self) -> bool:
        """Return True if the login button is visible on the page."""
        return self.is_visible(self.LOGIN_BUTTON)
