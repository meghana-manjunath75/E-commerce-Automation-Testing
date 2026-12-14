"""Page Object for the Morrow Market storefront homepage."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class HomePage(BasePage):
    """Encapsulates homepage navigation and its visible hero content."""

    HERO_HEADING = (By.CSS_SELECTOR, ".hero h1")

    def open(self, base_url: str) -> None:
        self.driver.get(base_url.rstrip("/") + "/")
        self.wait_for_visible(self.HERO_HEADING)
        self._record_step("Opened the Morrow Market homepage.")
        self._pause_if_demo("navigation_pause_ms")

    def get_hero_heading(self) -> str:
        return self.get_text(self.HERO_HEADING)
