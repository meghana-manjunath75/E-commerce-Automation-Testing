"""Legacy standalone catalogue regression cases, separate from the journey suite."""

from utils.storefront_scenarios import (
    tc04_browse_catalogue,
    tc05_sort_products,
)


def test_tc04_navigate_to_products_page(authenticated_driver, test_data):
    """TC04: Navigate to Products and verify the product catalogue is available."""
    tc04_browse_catalogue(authenticated_driver, test_data)


def test_tc05_sort_products_by_price_low_to_high(authenticated_driver, test_data):
    """TC05: Sort the product catalogue by ascending price."""
    tc05_sort_products(authenticated_driver, test_data)
