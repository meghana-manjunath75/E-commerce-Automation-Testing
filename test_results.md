# Test Execution Results

## Execution Summary

- **Target Application:** `https://www.saucedemo.com/`
- **Execution Command:** `.\venv\Scripts\pytest -v --html=reports/report.html --self-contained-html`
- **Environment:** Windows 11, Python 3.14.3, pytest 9.2.0, pytest-html 4.2.0, selenium 4.54.0, Google Chrome (headless)
- **Total Collected:** 12
- **Passed:** 12
- **Failed:** 0
- **Skipped:** 0
- **Duration:** 73.00s (0:01:12)
- **HTML Report:** [reports/report.html](reports/report.html)
- **Failure Screenshots:** None generated (all 12 tests passed; failure screenshots are automatically saved to `screenshots/` when any test fails)

## Detailed Test Case Results

| Test ID | Test Function | Module | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| TC01 | `test_tc01_login_with_valid_credentials` | `tests/test_login.py` | Navigates to `inventory.html` with heading `Products`. | Navigated to `inventory.html` and verified `Products` heading. | PASSED |
| TC02 | `test_tc02_login_with_invalid_credentials` | `tests/test_login.py` | Displays error containing `Username and password do not match any user in this service`. | Displayed expected authentication error message. | PASSED |
| TC03 | `test_tc03_login_with_empty_credentials` | `tests/test_login.py` | Displays error containing `Username is required`. | Displayed expected required-username error message. | PASSED |
| TC04 | `test_tc04_verify_navigation_to_products_page` | `tests/test_products.py` | Navigates to `inventory.html`, displays `Products` heading and at least one product. | Verified `inventory.html` URL, `Products` heading, and product count > 0. | PASSED |
| TC05 | `test_tc05_sort_products_by_price_low_to_high` | `tests/test_products.py` | Selecting `Price (low to high)` sorts product prices in ascending order. | Verified displayed prices match `sorted(displayed_prices)`. | PASSED |
| TC06 | `test_tc06_add_product_to_cart_and_validate_count` | `tests/test_cart.py` | Adding `Sauce Labs Backpack` updates the shopping cart badge count from `0` to `1`. | Cart badge updated from `0` to `1`. | PASSED |
| TC07 | `test_tc07_remove_product_from_shopping_cart` | `tests/test_cart.py` | Removing the added product empties the cart and resets badge count to `0`. | Cart items list became empty and badge count returned to `0`. | PASSED |
| TC08 | `test_tc08_verify_selected_products_and_quantities_in_cart` | `tests/test_cart.py` | Cart displays `Sauce Labs Backpack` and `Sauce Labs Bike Light`, each with quantity `1`. | Both products and quantity `1` verified on `cart.html`. | PASSED |
| TC09 | `test_tc09_proceed_to_checkout_with_valid_data` | `tests/test_checkout.py` | Entering valid customer info advances from `checkout-step-one.html` to `checkout-step-two.html` (`Checkout: Overview`). | Navigated to `checkout-step-two.html` with heading `Checkout: Overview`. | PASSED |
| TC10 | `test_tc10_checkout_validation_when_required_data_missing` | `tests/test_checkout.py` | Submitting checkout info with missing First Name displays `Error: First Name is required`. | Displayed expected validation error message. | PASSED |
| TC11 | `test_tc11_complete_checkout_and_verify_order_confirmation` | `tests/test_checkout.py` | Clicking Finish navigates to `checkout-complete.html` and displays `Thank you for your order!` and dispatch message. | Verified `checkout-complete.html`, `Thank you for your order!`, and `Your order has been dispatched`. | PASSED |
| TC12 | `test_tc12_logout_and_verify_login_page_navigation` | `tests/test_login.py` | Logging out from inventory page returns to login page with visible Login button and title `Swag Labs`. | Returned to login page; Login button visible and title `Swag Labs` verified. | PASSED |
