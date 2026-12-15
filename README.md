# Automated E-Commerce Website Testing Using Selenium

## 1. Project Title
**Morrow Market Demo Store and Selenium Regression Suite**

## 2. Abstract
This project includes a locally hosted, responsive demo storefront and a Selenium/Pytest framework. Its primary suite is one atomic end-to-end Pytest test that reports 12 customer journey stages in order, registering one unique account, signing in once, and reusing the same browser session through checkout and logout. The visible demo invokes the same journey implementation.

## 3. Problem Statement
Manual regression testing of e-commerce web applications (authentication, catalog sorting, cart state management, checkout validation, and session logout) is repetitive, time-consuming, and error-prone. Hardcoding test data or selectors inside test scripts further reduces maintainability when UI elements or test inputs change.

## 4. Objectives
- Automate end-to-end functional test scenarios for an e-commerce web application using real Chrome browser interactions.
- Separate test logic, page locators, and test data using the Page Object Model and an external JSON data source.
- Preserve one browser and authenticated session throughout the customer journey.
- Generate clear execution reports (terminal + self-contained HTML) and capture screenshots automatically on failures.

## 5. Scope
The storefront is an original local demo application, not a payment or fulfillment service. The primary journey is `TC01` registration, `TC02` login, `TC03` product browsing, `TC04` category filtering, `TC05` search, `TC06` price sorting, `TC07` cart addition, `TC08` cart updates/removal, `TC09` checkout details, `TC10` checkout validation, `TC11` order completion, and `TC12` logout. Legacy independent regression cases remain in `tests/regression/` and are intentionally excluded from default collection.

## 6. Tools and Technologies
- **Language:** Python 3.14
- **Browser Automation:** Selenium WebDriver (`selenium>=4.25.0`) with Selenium Manager
- **Test Runner & Fixtures:** Pytest (`pytest>=8.0.0`)
- **Reporting:** `pytest-html` (`pytest-html>=4.1.0`)
- **Test Data Format:** JSON (`config/test_data.json`)
- **Browser:** Google Chrome
- **Demo target:** FastAPI storefront on `http://127.0.0.1:3000/`

## 7. System Requirements
- Windows 10/11 (or macOS/Linux)
- Python 3.10+
- Google Chrome installed
- Network access may be needed for Selenium Manager to resolve ChromeDriver. Product photography and optional web fonts are served from public CDNs; core routes and test data are local.

## 8. Architecture
The framework follows a layered architecture:
1. **External Data Layer (`config/test_data.json`, `utils/config_reader.py`):** Stores all URLs, browser settings, credentials, product names, checkout inputs, and expected assertions outside the code.
2. **Fixture & Reporting Layer (`conftest.py`):** Creates one Chrome WebDriver for the complete journey, preserves browser state, captures failure screenshots, and exports per-stage results. Each executed journey stage also saves a Selenium screenshot in `screenshots/test_cases/`.
3. **Demo store (`demo_app/`):** FastAPI routes render the storefront and process sign-in, registration, catalog, wishlist, cart, and demo-checkout actions. CSS and small interaction helpers are in `demo_app/static/`.
4. **Page Object Layer (`pages/`):** `BasePage` provides shared explicit-wait helpers (`WebDriverWait`), while `LoginPage`, `InventoryPage`, `CartPage`, and `CheckoutPage` encapsulate stable storefront selectors and user actions.
5. **Test Layer (`tests/customer_journey/`):** One Pytest test calls 12 named page-object journey steps. `demo_mode/test_journey.py` invokes the exact same journey for visible presentation.

## 9. Folder Structure
```text
e-commerce automation/
├── config/
│   └── test_data.json
├── demo_app/
│   ├── server.py
│   └── static/
│       ├── app.js
│       └── styles.css
├── pages/
│   ├── base_page.py
│   ├── home_page.py
│   ├── login_page.py
│   ├── inventory_page.py
│   ├── cart_page.py
│   ├── checkout_page.py
│   └── registration_page.py
├── tests/
│   ├── customer_journey/
│   │   └── test_customer_journey.py
│   └── regression/               # legacy standalone cases; run explicitly
│       └── test_*.py
├── demo_mode/
│   └── test_journey.py
├── utils/
│   └── config_reader.py
├── reports/
│   └── report.html
├── screenshots/
│   └── test_cases/                # TC01–TC12 journey checkpoint evidence
├── conftest.py
├── pytest.ini
├── requirements.txt
├── README.md
└── test_results.md
```

## 10. Installation Procedure
1. Open a terminal in the project root directory.
2. Activate the virtual environment (or create one with `python -m venv venv`):
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

## 11. Configuration Instructions
All runtime settings and test data live in `config/test_data.json`:
- `base_url`: Local storefront home page (`http://127.0.0.1:3000`); tests do not target the VerityQA dashboard or SauceDemo.
- `browser`: `headless` (`true`/`false`), `window_width`, `window_height`, and `explicit_wait_seconds`
- `credentials`: valid and invalid login user objects
- `registration`: name, email prefix/domain, and password used with a per-run unique email
- `products`: Product names, expected quantity, and sort dropdown labels
- `checkout`: `valid` and `missing_first_name` customer form inputs
- `expected`: Expected URL fragments, headings, and validation/confirmation messages

To watch tests execute visibly in Chrome without editing JSON, pass `--headed` at the command line.

## 12. How to Execute Tests
Run the complete 12-stage customer journey in headless Chrome:
```powershell
.\.venv\Scripts\python.exe run_tests.py
```

Run the same journey in visible Chrome with presentation pacing:
```powershell
.\.venv\Scripts\python.exe run_demo.py
```

The visible demo accepts pacing options, for example:
```powershell
.\.venv\Scripts\python.exe run_demo.py --typing-ms 80 --pause-ms 1000 --page-pause-ms 1200 --hold-ms 2000
```
The dashboard offers **Run customer journey** and **Run visible demo**. Stages are individually reported but cannot be run independently because they share state.

## 13. How to Generate Reports
Runs generate stage-level JSON and Excel data plus an HTML journey report:
```powershell
.\.venv\Scripts\python.exe run_tests.py
```
See `test-results/latest.json`, `reports/test_cases_results.xlsx`, and `reports/customer_journey_report.html`. Dashboard executions also preserve run-specific reports and failure screenshots under `reports/runs/` and `screenshots/runs/`. Historical run folders are not overwritten.

The customer journey saves actual WebDriver screenshots after each successfully validated stage, and also attempts a screenshot when a stage fails. The files are named `TC01_registration.png`, `TC02_login.png`, `TC03_browse_products.png`, `TC04_category_filtering.png`, `TC05_product_search.png`, `TC06_price_sorting.png`, `TC07_add_to_cart.png`, `TC08_cart_management.png`, `TC09_checkout_details.png`, `TC10_checkout_validation.png`, `TC11_order_confirmation.png`, and `TC12_logout.png` in `screenshots/test_cases/`. A stage that was not reached does not receive a screenshot.

## 13.1 AI-Powered Natural Language Web Application Testing Agent
In addition to the 12-stage local storefront customer journey, this project includes an **AI-Powered Natural Language Web Application Testing Agent** (`agent/` + `dashboard/`).

### LLM API Configuration (Environment Variables)
The natural-language planner (`agent/planner.py`) supports any OpenAI-compatible chat-completions API provider via environment variables (never exposed to the frontend):
- `LLM_API_KEY` (or `OPENAI_API_KEY` / `GEMINI_API_KEY`) — Your API key
- `LLM_BASE_URL` — Optional endpoint URL (defaults to `https://api.openai.com/v1/chat/completions`)
- `LLM_MODEL` — Optional model name (defaults to `gpt-4o-mini`)

If no API key is configured, the planner uses a **clearly labeled rule-based fallback** (`planner_mode: "rule_based_fallback"`) for common web testing patterns (duplicate email registration, empty form submission, invalid login/password validation, and general page inspection).

### Starting the Demo Store & VerityQA Dashboard
Run the unified launcher script from the project root directory to start both servers, poll until both respond `HTTP 200`, and open both URLs in Google Chrome:
```powershell
powershell -ExecutionPolicy Bypass -File .\start_project.ps1
```
Press `Ctrl+C` in the terminal to stop both servers cleanly.

Or start them manually in separate terminals:
1. Start the local Morrow Market storefront (port `3000`):
   ```powershell
   .\venv\Scripts\python -m uvicorn demo_app.server:app --host 127.0.0.1 --port 3000
   ```
2. Start the VerityQA dashboard (port `8000`):
   ```powershell
   .\venv\Scripts\python -m uvicorn dashboard.app:app --reload
   ```
3. Open `http://127.0.0.1:3000/` to browse the storefront, or `http://127.0.0.1:8000` to use VerityQA and run the regression suite.

### AI Agent API Endpoints
- `POST /api/plan` — Converts a plain-English prompt into a Pydantic-validated `TestPlan` of restricted safe browser actions
- `POST /api/execute` — Launches a real Chrome WebDriver execution in the background
- `GET /api/execution/{execution_id}` — Returns live execution status, steps, assertions, and verdict (`PASS` / `FAIL` / `ERROR` / `BLOCKED`)
- `GET /api/execution/{execution_id}/stream` — Server-Sent Events (SSE) stream for live UI updates
- `GET /api/execution/{execution_id}/logs` — Returns structured browser logs (with password fields masked)
- `GET /api/execution/{execution_id}/screenshots` — Returns captured PNG screenshots
- `GET /api/history` — Returns persisted execution history (`reports/agent_history.json`)

## 14. Ordered Customer Journey
| ID | Test file | Coverage |
|---|---|---|
| TC01 | `tests/customer_journey/test_customer_journey.py` | Register a unique account; verify required, invalid email, and password-match validation |
| TC02 | Same atomic test | Reject invalid/empty login, then sign in once with the new account |
| TC03 | Same atomic test | Browse products and inspect names/prices |
| TC04 | Same atomic test | Filter and verify selected category |
| TC05 | Same atomic test | Search match and no-results behavior |
| TC06 | Same atomic test | Verify low-to-high and high-to-low sorting |
| TC07 | Same atomic test | Add two products and verify cart count/content |
| TC08 | Same atomic test | Verify prices/totals, increase quantity, remove a product |
| TC09 | Same atomic test | Continue with retained cart and enter delivery information |
| TC10 | Same atomic test | Validate missing required information and continue |
| TC11 | Same atomic test | Review summary and place demo order |
| TC12 | Same atomic test | Logout and verify protected account route redirects |

## 15. Execution Results
The latest actual run is recorded in `test-results/latest.json`, including an overall journey verdict, per-stage durations, skipped stages after failures, and the failed stage/reason when applicable. Do not treat older historical suite summaries as current results.

## 15.1 Presentation Demo Mode
`demo_mode/test_journey.py` calls the same 12-step customer journey used by the normal suite. It registers first, signs in once, continues through catalog and cart operations, completes the demo checkout, logs out, then closes the single browser. It does not create a second shopping session.

```powershell
.\.venv\Scripts\python.exe run_demo.py
```

For video recording with the configured defaults:
```powershell
.\.venv\Scripts\python.exe run_demo.py --typing-ms 80 --pause-ms 1000 --page-pause-ms 1200 --hold-ms 2000
```

## 16. Limitations
- Store accounts, cart contents, wishlist, and newsletter subscriptions use in-memory demo state and are cleared when the server restarts.
- Checkout is for browser-testing only: it does not collect card details, process payments, or ship products.
- Product imagery and optional typography are loaded from public CDNs; Selenium assertions do not depend on those resources.
- The checkout form has no delivery-date control. The journey records that limitation and does not fabricate date selection.
- Legacy standalone test files remain available for focused regression work, but default `pytest` and the dashboard run the atomic customer journey.

## 17. Future Enhancements
- Parallel execution with `pytest-xdist` to reduce total runtime.
- Cross-browser support (Edge, Firefox) configurable through `config/test_data.json`.
- CI/CD integration (GitHub Actions) to run the suite automatically on commits.

## 18. Conclusion
The framework demonstrates a clean, maintainable, and beginner-friendly Selenium + Pytest automation solution using externalized JSON test data, the Page Object Model, explicit waits, and automated HTML reporting.

## Assignment Guideline Mapping
- **External Data Requirement:** Satisfied via `config/test_data.json` and `utils/config_reader.py`; zero hardcoded inputs or expected strings in `tests/`.
- **Page Object Model:** Satisfied via `pages/base_page.py`, `login_page.py`, `registration_page.py`, `inventory_page.py`, `cart_page.py`, and `checkout_page.py`.
- **Browser Management:** Satisfied via `conftest.py` (`driver` fixture with Selenium Manager and safe `quit()` teardown).
- **Real Assertions & Reporting:** Satisfied via explicit Pytest assertions, stage-level JSON/Excel/HTML reports, failure screenshots, and `test-results/latest.json`.
