"""Reusable screenshot capture for customer-journey test evidence."""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent.parent
TEST_CASE_SCREENSHOTS = {
    "TC01": "TC01_registration.png",
    "TC02": "TC02_login.png",
    "TC03": "TC03_browse_products.png",
    "TC04": "TC04_category_filtering.png",
    "TC05": "TC05_product_search.png",
    "TC06": "TC06_price_sorting.png",
    "TC07": "TC07_add_to_cart.png",
    "TC08": "TC08_cart_management.png",
    "TC09": "TC09_checkout_details.png",
    "TC10": "TC10_checkout_validation.png",
    "TC11": "TC11_order_confirmation.png",
    "TC12": "TC12_logout.png",
}


def capture_test_case_screenshot(driver, test_id: str) -> str:
    """Capture and return a project-relative path for a journey-stage screenshot."""
    try:
        filename = TEST_CASE_SCREENSHOTS[test_id]
    except KeyError as exc:
        raise ValueError(f"No evidence screenshot filename is configured for {test_id}.") from exc

    screenshot_dir = PROJECT_ROOT / "screenshots" / "test_cases"
    screenshot_dir.mkdir(parents=True, exist_ok=True)
    screenshot_path = screenshot_dir / filename
    if not driver.save_screenshot(str(screenshot_path)):
        raise RuntimeError(f"WebDriver did not save the requested screenshot: {screenshot_path}")
    if not screenshot_path.is_file() or screenshot_path.stat().st_size == 0:
        raise RuntimeError(f"Screenshot file was not created or is empty: {screenshot_path}")

    return screenshot_path.relative_to(PROJECT_ROOT).as_posix()
