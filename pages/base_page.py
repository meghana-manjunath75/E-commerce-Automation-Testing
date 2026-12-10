"""Base Page class providing shared explicit-wait helpers and optional demo pacing."""

import time

from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException, TimeoutException
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    """Common browser interaction and synchronization methods."""

    def __init__(self, driver: WebDriver, timeout: int = 10) -> None:
        self.driver = driver
        self.wait = WebDriverWait(
            driver,
            timeout,
            ignored_exceptions=(StaleElementReferenceException,),
        )

    def _demo_cfg(self) -> dict:
        return getattr(self.driver, "_demo_config", {})

    def _record_step(self, message: str) -> None:
        steps = getattr(self.driver, "_demo_steps", None)
        if isinstance(steps, list):
            steps.append(message)
        cfg = self._demo_cfg()
        if cfg.get("verbose"):
            tc_id = cfg.get("test_case_id", "TEST")
            print(f"  [{tc_id}] {message}", flush=True)

    def _pause_if_demo(self) -> None:
        pause_ms = int(self._demo_cfg().get("pause_ms", 0))
        if pause_ms > 0:
            time.sleep(pause_ms / 1000.0)

    def wait_for_visible(self, locator: tuple[str, str]) -> WebElement:
        """Wait until an element is visible and return it."""
        return self.wait.until(EC.visibility_of_element_located(locator))

    def wait_for_clickable(self, locator: tuple[str, str]) -> WebElement:
        """Wait until an element is clickable and return it."""
        return self.wait.until(EC.element_to_be_clickable(locator))

    def click(self, locator: tuple[str, str]) -> None:
        """Wait for an element to be clickable and click it."""
        self.wait_for_clickable(locator).click()
        self._record_step(f"Clicked element {locator[1]}")
        self._pause_if_demo()

    def type_text(self, locator: tuple[str, str], text: str) -> None:
        """Clear an input field and enter the given text."""
        element = self.wait_for_visible(locator)
        element.clear()
        typing_ms = int(self._demo_cfg().get("typing_ms", 0))
        if text:
            if typing_ms > 0:
                delay = typing_ms / 1000.0
                for ch in text:
                    element.send_keys(ch)
                    time.sleep(delay)
            else:
                element.send_keys(text)
        masked = "********" if "password" in str(locator[1]).lower() else text
        self._record_step(f"Entered '{masked}' into {locator[1]}")
        self._pause_if_demo()

    def get_text(self, locator: tuple[str, str]) -> str:
        """Return visible text of the located element."""
        return self.wait_for_visible(locator).text.strip()

    def is_visible(self, locator: tuple[str, str]) -> bool:
        """Return True if the element becomes visible within the timeout, else False."""
        try:
            self.wait_for_visible(locator)
            return True
        except (TimeoutException, NoSuchElementException):
            return False

    def get_current_url(self) -> str:
        """Return the current browser URL."""
        return self.driver.current_url

    def get_page_title(self) -> str:
        """Return the current browser page title."""
        return self.driver.title
