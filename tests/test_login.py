"""Automated test cases for Login and Logout functionality (TC01, TC02, TC03, TC12)."""

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


def test_tc01_login_with_valid_credentials(driver, test_data):
    """TC01: Login using valid credentials from external JSON data."""
    timeout = test_data["browser"]["explicit_wait_seconds"]
    creds = test_data["credentials"]["valid"]
    expected = test_data["expected"]

    login_page = LoginPage(driver, timeout)
    login_page.login(creds["username"], creds["password"])

    inventory_page = InventoryPage(driver, timeout)
    assert expected["inventory_url_fragment"] in inventory_page.get_current_url()
    assert inventory_page.get_heading() == expected["products_heading"]


def test_tc02_login_with_invalid_credentials(driver, test_data):
    """TC02: Login using invalid credentials displays an error message."""
    timeout = test_data["browser"]["explicit_wait_seconds"]
    creds = test_data["credentials"]["invalid"]
    expected = test_data["expected"]

    login_page = LoginPage(driver, timeout)
    login_page.login(creds["username"], creds["password"])

    assert expected["login_error_invalid"] in login_page.get_error_message()


def test_tc03_login_with_empty_credentials(driver, test_data):
    """TC03: Login using empty credentials displays a required-username error."""
    timeout = test_data["browser"]["explicit_wait_seconds"]
    creds = test_data["credentials"]["empty"]
    expected = test_data["expected"]

    login_page = LoginPage(driver, timeout)
    login_page.login(creds["username"], creds["password"])

    assert expected["login_error_empty"] in login_page.get_error_message()


def test_tc12_logout_and_verify_login_page_navigation(driver, test_data):
    """TC12: Logout from inventory page and verify navigation back to login page."""
    timeout = test_data["browser"]["explicit_wait_seconds"]
    creds = test_data["credentials"]["valid"]
    expected = test_data["expected"]

    login_page = LoginPage(driver, timeout)
    login_page.login(creds["username"], creds["password"])

    inventory_page = InventoryPage(driver, timeout)
    assert expected["inventory_url_fragment"] in inventory_page.get_current_url()
    inventory_page.logout()

    assert login_page.is_login_button_displayed()
    assert expected["login_url_fragment"] in login_page.get_current_url()
    assert login_page.get_page_title() == expected["login_page_title"]
