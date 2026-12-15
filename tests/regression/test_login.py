"""Legacy standalone authentication regression cases, separate from the journey suite."""

from utils.storefront_scenarios import (
    tc01_valid_login,
    tc02_invalid_login,
    tc03_empty_login,
    tc12_logout,
)


def test_tc01_valid_user_login(driver, test_data):
    """TC01: Sign in with valid external test credentials."""
    tc01_valid_login(driver, test_data)


def test_tc02_invalid_login_credentials(driver, test_data):
    """TC02: Reject invalid external test credentials with a clear error."""
    tc02_invalid_login(driver, test_data)


def test_tc03_empty_login_credentials(driver, test_data):
    """TC03: Reject an empty sign-in form with the required-field message."""
    tc03_empty_login(driver, test_data)


def test_tc12_logout_and_verify_login_page(authenticated_driver, test_data):
    """TC12: Sign out and verify navigation back to the sign-in page."""
    tc12_logout(authenticated_driver, test_data)
