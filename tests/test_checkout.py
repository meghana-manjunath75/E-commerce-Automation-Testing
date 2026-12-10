"""Automated test cases for Checkout workflow (TC09, TC10, TC11)."""

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


def _login_add_product_and_open_checkout(driver, test_data) -> CheckoutPage:
    """Shared precondition helper: log in, add primary product, and open checkout."""
    timeout = test_data["browser"]["explicit_wait_seconds"]
    creds = test_data["credentials"]["valid"]
    product_name = test_data["products"]["primary_product"]

    LoginPage(driver, timeout).login(creds["username"], creds["password"])

    inventory_page = InventoryPage(driver, timeout)
    inventory_page.add_product_to_cart(product_name)
    inventory_page.open_cart()

    CartPage(driver, timeout).proceed_to_checkout()
    return CheckoutPage(driver, timeout)


def test_tc09_proceed_to_checkout_with_valid_data(driver, test_data):
    """TC09: Proceed to checkout with valid external customer data."""
    checkout_cfg = test_data["checkout"]["valid"]
    expected = test_data["expected"]

    checkout_page = _login_add_product_and_open_checkout(driver, test_data)
    assert expected["checkout_step_one_url_fragment"] in checkout_page.get_current_url()
    assert checkout_page.get_heading() == expected["checkout_info_heading"]

    checkout_page.fill_customer_information(
        checkout_cfg["first_name"],
        checkout_cfg["last_name"],
        checkout_cfg["postal_code"],
    )
    checkout_page.click_continue()

    assert expected["checkout_step_two_url_fragment"] in checkout_page.get_current_url()
    assert checkout_page.get_heading() == expected["checkout_overview_heading"]


def test_tc10_checkout_validation_when_required_data_missing(driver, test_data):
    """TC10: Validate checkout form error when required First Name is missing."""
    checkout_cfg = test_data["checkout"]["missing_first_name"]
    expected = test_data["expected"]

    checkout_page = _login_add_product_and_open_checkout(driver, test_data)
    checkout_page.fill_customer_information(
        checkout_cfg["first_name"],
        checkout_cfg["last_name"],
        checkout_cfg["postal_code"],
    )
    checkout_page.click_continue()

    assert expected["checkout_error_first_name"] in checkout_page.get_error_message()


def test_tc11_complete_checkout_and_verify_order_confirmation(driver, test_data):
    """TC11: Complete checkout and validate order confirmation heading and message."""
    checkout_cfg = test_data["checkout"]["valid"]
    expected = test_data["expected"]

    checkout_page = _login_add_product_and_open_checkout(driver, test_data)
    checkout_page.fill_customer_information(
        checkout_cfg["first_name"],
        checkout_cfg["last_name"],
        checkout_cfg["postal_code"],
    )
    checkout_page.click_continue()
    checkout_page.click_finish()

    assert expected["checkout_complete_url_fragment"] in checkout_page.get_current_url()
    assert checkout_page.get_order_confirmation_heading() == expected["order_complete_heading"]
    assert expected["order_complete_message"] in checkout_page.get_order_confirmation_message()
