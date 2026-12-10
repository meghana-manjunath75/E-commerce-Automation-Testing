"""Automated test cases for Products / Inventory page (TC04, TC05)."""

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


def test_tc04_verify_navigation_to_products_page(driver, test_data):
    """TC04: Verify successful navigation to the products page after login."""
    timeout = test_data["browser"]["explicit_wait_seconds"]
    creds = test_data["credentials"]["valid"]
    expected = test_data["expected"]

    login_page = LoginPage(driver, timeout)
    login_page.login(creds["username"], creds["password"])

    inventory_page = InventoryPage(driver, timeout)
    assert expected["inventory_url_fragment"] in inventory_page.get_current_url()
    assert inventory_page.get_heading() == expected["products_heading"]
    assert inventory_page.get_product_count() > 0


def test_tc05_sort_products_by_price_low_to_high(driver, test_data):
    """TC05: Sort products by price from low to high and validate ordering."""
    timeout = test_data["browser"]["explicit_wait_seconds"]
    creds = test_data["credentials"]["valid"]
    sort_option = test_data["products"]["sort_options"]["price_low_to_high"]

    login_page = LoginPage(driver, timeout)
    login_page.login(creds["username"], creds["password"])

    inventory_page = InventoryPage(driver, timeout)
    inventory_page.sort_by_visible_text(sort_option)

    displayed_prices = inventory_page.get_product_prices()
    assert len(displayed_prices) > 0
    assert displayed_prices == sorted(displayed_prices)
