"""Legacy standalone checkout regression cases, separate from the journey suite."""

from utils.storefront_scenarios import (
    tc09_proceed_to_checkout,
    tc10_checkout_validation,
    tc11_complete_checkout,
)


def test_tc09_proceed_to_checkout_with_valid_data(authenticated_driver, test_data):
    """TC09: Submit valid customer data and reach checkout overview."""
    tc09_proceed_to_checkout(authenticated_driver, test_data)


def test_tc10_checkout_validation_when_required_data_is_missing(authenticated_driver, test_data):
    """TC10: Reject checkout when required customer data is missing."""
    tc10_checkout_validation(authenticated_driver, test_data)


def test_tc11_complete_checkout_and_verify_order_confirmation(authenticated_driver, test_data):
    """TC11: Complete checkout and verify the order confirmation."""
    tc11_complete_checkout(authenticated_driver, test_data)
