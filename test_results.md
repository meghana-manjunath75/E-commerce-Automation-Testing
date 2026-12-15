# Customer Journey Test Results

## Latest verification

- **Target:** `http://127.0.0.1:3000/` (local Morrow Market storefront)
- **Automated journey:** `.\.venv\Scripts\python.exe run_tests.py` — 1 Pytest end-to-end test passed in 35.11 seconds; the report records a 22.142-second journey duration.
- **Visible demo:** `.\.venv\Scripts\python.exe run_demo.py --typing-ms 0 --pause-ms 0 --page-pause-ms 0 --result-hold-ms 0 --hold-ms 0` — 1 Pytest demo passed in 43.97 seconds; reported full journey duration was 38.453 seconds.
- **Stage results:** TC01–TC12 passed in order in the latest generated JSON, HTML, and Excel reports.
- **Browser/session:** One browser session per journey; registration once, login once, then logout at the end.
- **Delivery date:** The storefront does not provide a delivery-date control. The journey verifies the available delivery/customer information without simulating date selection.
- **Artifacts:** `test-results/latest.json`, `reports/customer_journey_report.html`, and `reports/test_cases_results.xlsx`.

## Ordered journey

| ID | Stage | Result |
|---|---|---|
| TC01 | User Registration | Passed |
| TC02 | User Login | Passed |
| TC03 | Browse Products | Passed |
| TC04 | Browse Products by Category | Passed |
| TC05 | Search Products | Passed |
| TC06 | Sort Products by Price | Passed |
| TC07 | Add Products to Cart | Passed |
| TC08 | View and Update Shopping Cart | Passed |
| TC09 | Proceed to Checkout | Passed |
| TC10 | Checkout Validation | Passed |
| TC11 | Complete Order | Passed |
| TC12 | Logout | Passed |

These are actual results from the latest complete journey execution, not assumed or fabricated outcomes. Any later run replaces the latest-result artifacts with its actual stage statuses.
