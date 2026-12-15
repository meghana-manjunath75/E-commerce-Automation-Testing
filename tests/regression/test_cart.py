"""Legacy standalone cart regression cases, separate from the journey suite."""

from utils.storefront_scenarios import (
    tc06_add_product,
    tc07_remove_product,
    tc08_verify_selected_products,
)


def test_tc06_add_product_to_cart_and_validate_count(authenticated_driver, test_data):
    """TC06: Add one product to the cart and verify the cart count."""
    tc06_add_product(authenticated_driver, test_data)


def test_tc07_remove_product_from_cart(authenticated_driver, test_data):
    """TC07: Remove a cart product and verify it is no longer present."""
    tc07_remove_product(authenticated_driver, test_data)


def test_tc08_verify_selected_products_and_quantities(authenticated_driver, test_data):
    """TC08: Verify selected products and their quantities in the cart."""
    tc08_verify_selected_products(authenticated_driver, test_data)
