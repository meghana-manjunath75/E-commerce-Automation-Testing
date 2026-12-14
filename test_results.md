# Test Execution Results

## Summary

- **Target:** `http://127.0.0.1:3000/` (local Morrow Market storefront)
- **Independent regression:** 13 passed, 0 failed, 0 skipped; headed Chrome; 25.67 seconds
- **Presentation demo:** 15 passed, 0 failed, 0 skipped; headed Chrome; 192.46 seconds
- **Regression report:** `reports/validation_13_case.html`
- **Presentation report:** `reports/validation_presentation_demo.html`
- **Registration:** Unique email generated from external test data for each run; required-field validation, success message, and sign-in verified.
- **Shopping demo:** One Chrome session; registration → login → logout, then one sign-in for the continuous shopping journey. Search, filters/sorting, product details, cart count/quantities/totals, removal, checkout validation, and confirmation all passed.

## Independent Regression Cases

| ID | Test function | File | Result |
|---|---|---|---|
| TC01 | `test_tc01_valid_user_login` | `tests/test_login.py` | Passed |
| TC02 | `test_tc02_invalid_login_credentials` | `tests/test_login.py` | Passed |
| TC03 | `test_tc03_empty_login_credentials` | `tests/test_login.py` | Passed |
| TC04 | `test_tc04_navigate_to_products_page` | `tests/test_products.py` | Passed |
| TC05 | `test_tc05_sort_products_by_price_low_to_high` | `tests/test_products.py` | Passed |
| TC06 | `test_tc06_add_product_to_cart_and_validate_count` | `tests/test_cart.py` | Passed |
| TC07 | `test_tc07_remove_product_from_cart` | `tests/test_cart.py` | Passed |
| TC08 | `test_tc08_verify_selected_products_and_quantities` | `tests/test_cart.py` | Passed |
| TC09 | `test_tc09_proceed_to_checkout_with_valid_data` | `tests/test_checkout.py` | Passed |
| TC10 | `test_tc10_checkout_validation_when_required_data_is_missing` | `tests/test_checkout.py` | Passed |
| TC11 | `test_tc11_complete_checkout_and_verify_order_confirmation` | `tests/test_checkout.py` | Passed |
| TC12 | `test_tc12_logout_and_verify_login_page` | `tests/test_login.py` | Passed |
| TC13 | `test_tc13_new_user_registration` | `tests/test_registration.py` | Passed |

## Presentation Flow

`demo_mode/test_journey.py` collected and passed all 15 steps, in order:

1. TC13 register a unique account.
2. TC01 sign in with that account.
3. TC12 sign out.
4. SHOP01 open the homepage and sign in once for the shopping journey.
5. SHOP02 browse the catalogue.
6. SHOP03 search products.
7. SHOP04 filter and sort.
8. SHOP05 inspect product details and wishlist.
9. SHOP06 add the first product.
10. SHOP07 add a second product and inspect the cart.
11. SHOP08 update quantity and verify totals.
12. SHOP09 remove one product and verify remaining totals.
13. SHOP10 demonstrate checkout validation.
14. SHOP11 enter valid details and review the order.
15. SHOP12 place the demo order and verify confirmation.

All demo actions use the same visible browser. Demo-only pacing defaults are 80 ms per typed character, 1000 ms per action, 1200 ms after navigation, and a 2000 ms result hold; the independent regression suite has no presentation sleeps.
