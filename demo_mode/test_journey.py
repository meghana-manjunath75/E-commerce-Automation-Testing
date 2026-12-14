"""Presentation flow: account lifecycle followed by one continuous shopping session."""

from pages.checkout_page import CheckoutPage
from pages.home_page import HomePage
from pages.registration_page import RegistrationPage
from utils.storefront_scenarios import (
    complete_checkout_from_overview,
    create_registration_account,
    demo_remove_secondary_and_verify_totals,
    tc01_valid_login,
    tc03_browse_catalogue,
    tc04_search_products,
    tc05_filter_and_sort_products,
    tc06_view_product_details,
    tc07_add_product,
    tc08_add_multiple_products,
    tc09_update_quantity,
    tc11_checkout_validation,
    tc12_checkout_review,
    tc12_logout,
)


def test_tc13_demo_registration(demo_driver, test_data):
    """TC13: Register a repeat-safe new account and show the success message."""
    create_registration_account(demo_driver, test_data)
    RegistrationPage(
        demo_driver, test_data["browser"]["explicit_wait_seconds"]
    ).return_to_store()


def test_tc01_demo_valid_login(demo_driver, test_data):
    """TC01: Sign in with the account created in the preceding presentation step."""
    account = demo_driver._registered_demo_account
    tc01_valid_login(
        demo_driver,
        test_data,
        from_homepage=True,
        credentials=account,
    )


def test_tc12_demo_logout(demo_driver, test_data):
    """TC12: Sign out and visibly return to the sign-in page."""
    tc12_logout(demo_driver, test_data)


def test_shop01_demo_homepage_and_login(demo_driver, test_data):
    """SHOP01: Browse the homepage and sign in once for the shopping journey."""
    home = HomePage(demo_driver, test_data["browser"]["explicit_wait_seconds"])
    home.open(test_data["base_url"])
    assert "Find your" in home.get_hero_heading()
    tc01_valid_login(demo_driver, test_data, from_homepage=True)


def test_shop02_demo_browse_catalogue(demo_driver, test_data):
    """SHOP02: Browse the complete product catalogue."""
    tc03_browse_catalogue(demo_driver, test_data)


def test_shop03_demo_search_products(demo_driver, test_data):
    """SHOP03: Search the catalogue and verify the matching products."""
    tc04_search_products(demo_driver, test_data)


def test_shop04_demo_filters_and_sorting(demo_driver, test_data):
    """SHOP04: Apply category and price filters, then sort the results."""
    tc05_filter_and_sort_products(demo_driver, test_data)


def test_shop05_demo_product_details(demo_driver, test_data):
    """SHOP05: Open product details and demonstrate wishlist interaction."""
    tc06_view_product_details(demo_driver, test_data)


def test_shop06_demo_add_first_product(demo_driver, test_data):
    """SHOP06: Add the first item to the shopping bag."""
    tc07_add_product(demo_driver, test_data)


def test_shop07_demo_add_second_product_and_open_cart(demo_driver, test_data):
    """SHOP07: Add a second item and verify both products and the cart count."""
    tc08_add_multiple_products(demo_driver, test_data)


def test_shop08_demo_update_quantity_and_totals(demo_driver, test_data):
    """SHOP08: Increase a quantity and verify calculated cart totals."""
    tc09_update_quantity(demo_driver, test_data)


def test_shop09_demo_remove_one_product(demo_driver, test_data):
    """SHOP09: Remove one item and verify the remaining items and totals."""
    demo_remove_secondary_and_verify_totals(demo_driver, test_data)


def test_shop10_demo_checkout_validation(demo_driver, test_data):
    """SHOP10: Show required-field validation during checkout."""
    tc11_checkout_validation(demo_driver, test_data)


def test_shop11_demo_checkout_review(demo_driver, test_data):
    """SHOP11: Enter valid delivery details and review the order."""
    tc12_checkout_review(demo_driver, test_data)


def test_shop12_demo_order_confirmation(demo_driver, test_data):
    """SHOP12: Place the demo order and verify the confirmation page."""
    complete_checkout_from_overview(
        CheckoutPage(demo_driver, test_data["browser"]["explicit_wait_seconds"]),
        test_data,
    )
