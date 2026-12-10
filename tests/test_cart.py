"""Automated test cases for Shopping Cart functionality (TC06, TC07, TC08)."""

from pages.cart_page import CartPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


def test_tc06_add_product_to_cart_and_validate_count(driver, test_data):
    """TC06: Add a product to the shopping cart and validate the cart badge count."""
    timeout = test_data["browser"]["explicit_wait_seconds"]
    creds = test_data["credentials"]["valid"]
    product_name = test_data["products"]["primary_product"]

    LoginPage(driver, timeout).login(creds["username"], creds["password"])

    inventory_page = InventoryPage(driver, timeout)
    assert inventory_page.get_cart_badge_count() == 0

    inventory_page.add_product_to_cart(product_name)
    assert inventory_page.get_cart_badge_count() == 1


def test_tc07_remove_product_from_shopping_cart(driver, test_data):
    """TC07: Remove an added product from the shopping cart."""
    timeout = test_data["browser"]["explicit_wait_seconds"]
    creds = test_data["credentials"]["valid"]
    product_name = test_data["products"]["primary_product"]

    LoginPage(driver, timeout).login(creds["username"], creds["password"])

    inventory_page = InventoryPage(driver, timeout)
    inventory_page.add_product_to_cart(product_name)
    assert inventory_page.get_cart_badge_count() == 1

    inventory_page.open_cart()
    cart_page = CartPage(driver, timeout)
    cart_page.remove_product(product_name)

    assert cart_page.get_cart_items_with_quantities() == []
    assert inventory_page.get_cart_badge_count() == 0


def test_tc08_verify_selected_products_and_quantities_in_cart(driver, test_data):
    """TC08: Verify selected products and their quantities on the cart page."""
    timeout = test_data["browser"]["explicit_wait_seconds"]
    creds = test_data["credentials"]["valid"]
    products_cfg = test_data["products"]
    expected = test_data["expected"]

    first_product = products_cfg["primary_product"]
    second_product = products_cfg["secondary_product"]
    expected_qty = products_cfg["expected_single_quantity"]

    LoginPage(driver, timeout).login(creds["username"], creds["password"])

    inventory_page = InventoryPage(driver, timeout)
    inventory_page.add_product_to_cart(first_product)
    inventory_page.add_product_to_cart(second_product)
    assert inventory_page.get_cart_badge_count() == 2

    inventory_page.open_cart()
    cart_page = CartPage(driver, timeout)
    assert expected["cart_url_fragment"] in cart_page.get_current_url()
    assert cart_page.get_heading() == expected["cart_heading"]

    cart_items = cart_page.get_cart_items_with_quantities()
    assert (first_product, expected_qty) in cart_items
    assert (second_product, expected_qty) in cart_items
    assert len(cart_items) == 2
