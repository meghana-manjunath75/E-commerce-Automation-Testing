"""Legacy standalone registration regression case, separate from the journey suite."""

from utils.storefront_scenarios import tc13_new_user_registration


def test_tc13_new_user_registration(driver, test_data):
    """TC13: Enforce required fields, register a unique user, and sign in successfully."""
    tc13_new_user_registration(driver, test_data)
