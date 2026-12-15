"""Single-session customer journey used by pytest and the visible demo."""

from datetime import datetime, timezone
import time
import uuid

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.home_page import HomePage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from pages.registration_page import RegistrationPage
from utils.screenshot_helper import capture_test_case_screenshot


JOURNEY_STAGES = [
    {
        "test_id": "TC01",
        "name": "User Registration",
        "description": "Validate the registration form and create a unique customer account.",
        "expected_result": "Registration validation is shown and the new account is created successfully.",
    },
    {
        "test_id": "TC02",
        "name": "User Login",
        "description": "Sign in once with the newly registered account.",
        "expected_result": "The new account opens an authenticated session.",
    },
    {
        "test_id": "TC03",
        "name": "Browse Products",
        "description": "Inspect the product listing and verify product names, prices, and availability.",
        "expected_result": "The product listing contains products with meaningful names and positive prices.",
    },
    {
        "test_id": "TC04",
        "name": "Category Filtering",
        "description": "Filter by a category and verify every visible product belongs to it.",
        "expected_result": "Category filtering displays only products in the selected category.",
    },
    {
        "test_id": "TC05",
        "name": "Product Search",
        "description": "Search for a matching product and verify the no-results state for an unknown name.",
        "expected_result": "Matching search results and the empty-results message are both correct.",
    },
    {
        "test_id": "TC06",
        "name": "Price Sorting",
        "description": "Sort the catalogue from low to high and high to low.",
        "expected_result": "Displayed prices match the selected ascending and descending order.",
    },
    {
        "test_id": "TC07",
        "name": "Add Products to Cart",
        "description": "Add two selected products and verify cart count and product selection.",
        "expected_result": "Both selected products appear in the cart and the badge count is correct.",
    },
    {
        "test_id": "TC08",
        "name": "Cart Management",
        "description": "Verify cart contents and totals, increase quantity, then remove one product.",
        "expected_result": "Quantities, subtotal, delivery charge, total, and removal are reflected correctly.",
    },
    {
        "test_id": "TC09",
        "name": "Proceed to Checkout",
        "description": "Continue from the existing cart and verify checkout details and retained items.",
        "expected_result": "Checkout opens with the existing cart items and customer delivery fields.",
    },
    {
        "test_id": "TC10",
        "name": "Checkout Validation",
        "description": "Submit checkout with a required field missing, then provide valid details.",
        "expected_result": "The missing-field message is displayed and valid details advance to order review.",
    },
    {
        "test_id": "TC11",
        "name": "Complete Order",
        "description": "Review products, quantities, totals, and delivery details before placing the order.",
        "expected_result": "The demo order completes and the storefront displays its confirmation.",
    },
    {
        "test_id": "TC12",
        "name": "Logout",
        "description": "Sign out and confirm protected account and checkout pages require authentication.",
        "expected_result": "Logout returns to sign in and protected routes redirect unauthenticated users.",
    },
]


class JourneyReporter:
    """Track truthful per-stage results for one stateful pytest test."""

    def __init__(self, driver, test_data: dict) -> None:
        self.driver = driver
        self.test_data = test_data
        self.started_at = datetime.now(timezone.utc)
        self.finished_at: str | None = None
        self.active_test_id: str | None = None
        self.failed_stage: str | None = None
        self.failure_reason: str | None = None
        self.stages = [
            {
                **stage,
                "status": "Pending",
                "duration": 0.0,
                "current_action": "",
                "steps_executed": [],
                "actual_result": "",
                "error_message": "",
                "screenshot": None,
            }
            for stage in JOURNEY_STAGES
        ]
        self._notify()

    def run(self, test_id: str, action) -> None:
        stage = next(stage for stage in self.stages if stage["test_id"] == test_id)
        self.active_test_id = test_id
        stage_start = time.monotonic()
        stage["status"] = "Running"
        stage["current_action"] = f"Executing {stage['name']}."
        driver_steps = getattr(self.driver, "_demo_steps", [])
        steps_start = len(driver_steps)
        self.driver._demo_config["test_case_id"] = test_id
        self._notify()
        try:
            action()
        except Exception as exc:
            stage["status"] = "Failed"
            stage["error_message"] = f"{type(exc).__name__}: {exc}"
            stage["actual_result"] = stage["error_message"]
            stage["current_action"] = "Stage failed."
            self.failed_stage = test_id
            self.failure_reason = stage["error_message"]
            if not stage["screenshot"]:
                try:
                    stage["screenshot"] = capture_test_case_screenshot(self.driver, test_id)
                except Exception as screenshot_exc:
                    screenshot_error = (
                        f"Screenshot capture failed: {type(screenshot_exc).__name__}: "
                        f"{screenshot_exc}"
                    )
                    stage["error_message"] = f"{stage['error_message']}; {screenshot_error}"
                    stage["actual_result"] = stage["error_message"]
                    self.failure_reason = stage["error_message"]
            raise
        else:
            if not stage["screenshot"]:
                try:
                    stage["screenshot"] = capture_test_case_screenshot(self.driver, test_id)
                except Exception as exc:
                    stage["status"] = "Failed"
                    stage["error_message"] = (
                        f"Screenshot capture failed: {type(exc).__name__}: {exc}"
                    )
                    stage["actual_result"] = stage["error_message"]
                    stage["current_action"] = "Stage evidence capture failed."
                    self.failed_stage = test_id
                    self.failure_reason = stage["error_message"]
                    raise
            stage["status"] = "Passed"
            stage["actual_result"] = (
                f"All stage assertions passed. Screenshot: {stage['screenshot']}."
            )
            stage["current_action"] = "Stage assertions passed and screenshot captured."
        finally:
            stage["duration"] = round(time.monotonic() - stage_start, 3)
            stage["steps_executed"] = list(driver_steps[steps_start:])
            if self.driver._demo_config.get("result_hold_ms", 0):
                time.sleep(self.driver._demo_config["result_hold_ms"] / 1000)
            self._notify()

    def capture_checkpoint(self, test_id: str) -> str:
        """Capture a stage screenshot before its workflow moves to a later page."""
        stage = next(stage for stage in self.stages if stage["test_id"] == test_id)
        screenshot = capture_test_case_screenshot(self.driver, test_id)
        stage["screenshot"] = screenshot
        stage["current_action"] = "Checkpoint screenshot captured."
        self._notify()
        return screenshot

    def finish(self) -> None:
        for stage in self.stages:
            if stage["status"] == "Pending":
                stage["status"] = "Skipped"
                stage["actual_result"] = "Not executed because the journey stopped at an earlier stage."
        self.active_test_id = None
        self.finished_at = datetime.now(timezone.utc).isoformat()
        self._notify()

    @property
    def status(self) -> str:
        if self.failed_stage:
            return "Failed"
        if all(stage["status"] == "Passed" for stage in self.stages):
            return "Passed"
        if any(stage["status"] == "Running" for stage in self.stages):
            return "Running"
        return "Error"

    @property
    def duration(self) -> float:
        return round(sum(stage["duration"] for stage in self.stages), 3)

    def as_result(self) -> dict:
        return {
            "status": self.status,
            "failed_stage": self.failed_stage,
            "failure_reason": self.failure_reason,
            "duration": self.duration,
            "started_at": self.started_at.isoformat(),
            "finished_at": self.finished_at,
            "stages": self.stages,
        }

    def _notify(self) -> None:
        callback = getattr(self.driver, "_journey_report_callback", None)
        if callable(callback):
            callback(self.as_result())


class CustomerJourney:
    """Page-object workflows for the 12 ordered customer journey stages."""

    def __init__(self, driver, test_data: dict, reporter: JourneyReporter) -> None:
        self.driver = driver
        self.data = test_data
        self.reporter = reporter
        self.timeout = int(test_data["browser"]["explicit_wait_seconds"])
        self.registration_page = RegistrationPage(driver, self.timeout)
        self.inventory = InventoryPage(driver, self.timeout)
        self.cart = CartPage(driver, self.timeout)
        self.checkout = CheckoutPage(driver, self.timeout)
        self.account: dict[str, str] | None = None
        self.delivery_date_supported = False

    def execute(self) -> None:
        steps = [
            ("TC01", self.register),
            ("TC02", self.login),
            ("TC03", self.browse_products),
            ("TC04", self.browse_category),
            ("TC05", self.search_products),
            ("TC06", self.sort_prices),
            ("TC07", self.add_products),
            ("TC08", self.update_cart),
            ("TC09", self.proceed_to_checkout),
            ("TC10", self.validate_checkout),
            ("TC11", self.complete_order),
            ("TC12", self.logout),
        ]
        try:
            for test_id, action in steps:
                self.reporter.run(test_id, action)
        finally:
            self.reporter.finish()

    def register(self) -> None:
        registration = self.data["registration"]
        self.registration_page.open(self.data["base_url"])
        assert self.registration_page.form_fields_are_displayed()
        assert self.registration_page.required_fields_are_enforced()
        invalid_email = self.registration_page.email_is_invalid("not-an-email")
        assert invalid_email, "The email field must reject an invalid email address."
        session_cookie = self._session_cookie_value()
        email = (
            f"{registration['email_prefix']}.{uuid.uuid4().hex[:12]}@"
            f"{registration['email_domain']}"
        )
        self.registration_page.submit_registration(
            registration["name"],
            email,
            registration["password"],
            "mismatched-password",
        )
        assert self.data["expected"]["registration_password_mismatch"] in self.registration_page.get_error_message()
        self.account = {
            "name": registration["name"],
            "username": email,
            "password": registration["password"],
        }
        self.registration_page.submit_registration(
            self.account["name"],
            self.account["username"],
            self.account["password"],
            registration["confirm_password"],
        )
        assert self.data["expected"]["registration_success_contains"] in self.registration_page.get_success_message()
        self.driver._journey_account = self.account
        self.driver._journey_session_cookie = session_cookie

    def login(self) -> None:
        assert self.account is not None, "Registration must succeed before login."
        login = LoginPage(self.driver, self.timeout)
        login.open(self.data["base_url"] + "/login")
        login.login(self.account["username"], self.account["password"])
        self.inventory.wait.until(
            lambda browser: self.data["expected"]["inventory_url_fragment"] in browser.current_url
        )
        assert self.inventory.get_heading() == self.data["expected"]["products_heading"]
        assert self._session_cookie_value() == self.driver._journey_session_cookie, (
            "The authenticated customer journey must retain its original browser session."
        )

    def browse_products(self) -> None:
        self.inventory.open_catalogue(self.data["base_url"])
        assert self.inventory.get_product_count() > 0
        names = self.inventory.get_product_names()
        prices = self.inventory.get_product_prices()
        assert names and len(names) == len(prices)
        assert all(name and price > 0 for name, price in zip(names, prices))

    def browse_category(self) -> None:
        products = self.data["products"]
        self.inventory.filter_by_category(products["filter_category"])
        names = self.inventory.get_product_names()
        categories = self.inventory.get_product_categories()
        assert names, "The selected category should contain products."
        assert categories and all(
            category.casefold() == products["filter_category"].casefold()
            for category in categories
        )
        self.reporter.capture_checkpoint("TC04")
        self.inventory.open_shop_all()

    def search_products(self) -> None:
        products = self.data["products"]
        self.inventory.search_products(products["search_term"])
        names = self.inventory.get_product_names()
        assert products["primary_product"] in names
        assert all(products["search_term"].casefold() in name.casefold() for name in names)
        self.reporter.capture_checkpoint("TC05")
        self.inventory.search_products("no-such-product-journey")
        assert self.inventory.is_no_results_displayed()
        self.inventory.open_shop_all()

    def sort_prices(self) -> None:
        options = self.data["products"]["sort_options"]
        self.inventory.sort_by_visible_text(options["price_low_to_high"])
        prices = self.inventory.get_product_prices()
        assert prices and prices == sorted(prices)
        self.inventory.sort_by_visible_text(options["price_high_to_low"])
        prices = self.inventory.get_product_prices()
        assert prices and prices == sorted(prices, reverse=True)

    def add_products(self) -> None:
        products = self.data["products"]
        assert self.inventory.get_cart_badge_count() == 0
        self.inventory.add_product_to_cart(products["primary_product"])
        self.inventory.add_product_to_cart(products["secondary_product"])
        assert self.inventory.get_cart_badge_count() == 2
        self.inventory.open_cart()
        expected = {
            (products["primary_product"], "1"),
            (products["secondary_product"], "1"),
        }
        assert set(self.cart.get_cart_items_with_quantities()) == expected

    def update_cart(self) -> None:
        products = self.data["products"]
        self.cart.increase_quantity(products["primary_product"])
        subtotal = float(products["primary_price"]) * 2 + float(products["secondary_price"])
        assert self.cart.get_quantity(products["primary_product"]) == 2
        cart_prices = self.cart.get_cart_prices()
        assert cart_prices[products["primary_product"]] == (
            float(products["primary_price"]),
            float(products["primary_price"]) * 2,
        )
        assert cart_prices[products["secondary_product"]] == (
            float(products["secondary_price"]),
            float(products["secondary_price"]),
        )
        self._assert_cart_totals(subtotal)
        self.cart.remove_product(products["secondary_product"])
        remaining_subtotal = float(products["primary_price"]) * 2
        assert self.cart.get_cart_items_with_quantities() == [(products["primary_product"], "2")]
        self._assert_cart_totals(remaining_subtotal)
        assert self.inventory.get_cart_badge_count() == 2

    def proceed_to_checkout(self) -> None:
        self.cart.proceed_to_checkout()
        self.driver_wait_url("checkout-step-one.html")
        assert self.checkout.get_heading() == self.data["expected"]["checkout_info_heading"]
        products = self.data["products"]
        assert self.checkout.get_summary_items() == [
            (products["primary_product"], "2")
        ]
        self._fill_valid_checkout()
        values = self.data["checkout"]["valid"]
        assert self.checkout.get_customer_information() == values
        assert self.checkout.get_order_total() == float(products["primary_price"]) * 2
        self.delivery_date_supported = self.checkout.has_delivery_date_field()
        if not self.delivery_date_supported:
            self.driver._demo_steps.append(
                "Delivery-date selection is not supported by this storefront checkout."
            )

    def validate_checkout(self) -> None:
        values = self.data["checkout"]["missing_first_name"]
        self.checkout.fill_customer_information(
            values["first_name"], values["last_name"], values["postal_code"],
            values["address"], values["city"], values["email"],
        )
        self.checkout.click_continue()
        assert self.data["expected"]["checkout_error_first_name"] in self.checkout.get_error_message()
        self.reporter.capture_checkpoint("TC10")
        self._fill_valid_checkout()
        self.checkout.click_continue()
        self.driver_wait_url("checkout-step-two.html")
        assert self.checkout.get_heading() == self.data["expected"]["checkout_overview_heading"]

    def complete_order(self) -> None:
        products = self.data["products"]
        assert self.checkout.get_summary_items() == [
            (products["primary_product"], "2")
        ]
        assert self.checkout.get_summary_prices() == {
            products["primary_product"]: float(products["primary_price"]) * 2
        }
        assert self.checkout.get_delivery_details() == (
            self.data["checkout"]["valid"]["first_name"],
            self.data["checkout"]["valid"]["last_name"],
            self.data["checkout"]["valid"]["address"],
            self.data["checkout"]["valid"]["city"],
            self.data["checkout"]["valid"]["postal_code"],
            self.data["checkout"]["valid"]["email"],
        )
        self.checkout.click_finish()
        self.driver_wait_url("checkout-complete.html")
        assert self.checkout.get_order_confirmation_heading() == self.data["expected"]["order_complete_heading"]
        assert self.data["expected"]["order_complete_message"] in self.checkout.get_order_confirmation_message()

    def logout(self) -> None:
        self.inventory.logout()
        login = LoginPage(self.driver, self.timeout)
        self.inventory.wait.until(
            lambda browser: self.data["expected"]["login_url_fragment"] in browser.current_url
        )
        assert login.is_login_button_displayed()
        self.driver.get(self.data["base_url"] + "/profile.html")
        self.inventory.wait.until(
            lambda browser: self.data["expected"]["login_url_fragment"] in browser.current_url
        )
        assert login.is_login_button_displayed()

    def _fill_valid_checkout(self) -> None:
        values = self.data["checkout"]["valid"]
        self.checkout.fill_customer_information(
            values["first_name"], values["last_name"], values["postal_code"],
            values["address"], values["city"], values["email"],
        )

    def _assert_cart_totals(self, subtotal: float) -> None:
        shipping = self.data["shipping"]
        expected_shipping = 0.0 if subtotal >= float(shipping["free_over"]) else float(shipping["standard_cost"])
        assert self.cart.get_subtotal() == subtotal
        assert self.cart.get_shipping() == expected_shipping
        assert self.cart.get_total() == subtotal + expected_shipping

    def driver_wait_url(self, fragment: str) -> None:
        self.inventory.wait.until(lambda browser: fragment in browser.current_url)

    def _session_cookie_value(self) -> str | None:
        cookie = next(
            (cookie for cookie in self.driver.get_cookies() if cookie["name"] == "demo_session"),
            None,
        )
        return cookie["value"] if cookie else None
