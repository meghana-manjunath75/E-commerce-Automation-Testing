# Automated E-Commerce Website Testing Using Selenium

## 1. Project Title
**Automated E-Commerce Website Testing Using Selenium WebDriver, Pytest, and Page Object Model (SauceDemo)**

## 2. Abstract
This project implements a modular, data-driven browser automation framework using Python, Selenium WebDriver, and Pytest to test core e-commerce user journeys on `https://www.saucedemo.com/`. All test inputs, credentials, product names, sorting options, checkout details, and expected validation messages are externalized in a JSON configuration file and loaded dynamically via a reusable reader. Page interactions and locators are encapsulated using the Page Object Model (POM), and execution produces both terminal summaries and a self-contained HTML report with automatic failure screenshots.

## 3. Problem Statement
Manual regression testing of e-commerce web applications (authentication, catalog sorting, cart state management, checkout validation, and session logout) is repetitive, time-consuming, and error-prone. Hardcoding test data or selectors inside test scripts further reduces maintainability when UI elements or test inputs change.

## 4. Objectives
- Automate end-to-end functional test scenarios for an e-commerce web application using real Chrome browser interactions.
- Separate test logic, page locators, and test data using the Page Object Model and an external JSON data source.
- Ensure every test runs independently with a fresh browser session and explicit synchronization waits.
- Generate clear execution reports (terminal + self-contained HTML) and capture screenshots automatically on failures.

## 5. Scope
The test suite covers 12 functional test cases (`TC01`–`TC12`) on `https://www.saucedemo.com/`:
- Authentication (valid, invalid, and empty credentials) and logout
- Product catalog navigation and price sorting (low to high)
- Shopping cart operations (add, remove, verify items and quantities)
- Checkout flow (valid progression, missing required field validation, and order completion)

## 6. Tools and Technologies
- **Language:** Python 3.14
- **Browser Automation:** Selenium WebDriver (`selenium>=4.25.0`) with Selenium Manager
- **Test Runner & Fixtures:** Pytest (`pytest>=8.0.0`)
- **Reporting:** `pytest-html` (`pytest-html>=4.1.0`)
- **Test Data Format:** JSON (`config/test_data.json`)
- **Browser:** Google Chrome

## 7. System Requirements
- Windows 10/11 (or macOS/Linux)
- Python 3.10+
- Google Chrome installed
- Active internet connection to reach `https://www.saucedemo.com/` and allow Selenium Manager to resolve the matching ChromeDriver

## 8. Architecture
The framework follows a layered architecture:
1. **External Data Layer (`config/test_data.json`, `utils/config_reader.py`):** Stores all URLs, browser settings, credentials, product names, checkout inputs, and expected assertions outside the code.
2. **Fixture & Reporting Layer (`conftest.py`):** Manages per-test Chrome WebDriver creation/teardown, loads session-wide test data, and captures screenshots on test failures.
3. **Page Object Layer (`pages/`):** `BasePage` provides shared explicit-wait helpers (`WebDriverWait`), while `LoginPage`, `InventoryPage`, `CartPage`, and `CheckoutPage` encapsulate page-specific locators and user actions.
4. **Test Layer (`tests/`):** Contains 12 independent Pytest functions (`test_tc01_*` through `test_tc12_*`) that perform real browser assertions without hardcoded inputs or locators.

## 9. Folder Structure
```text
e-commerce automation/
├── config/
│   └── test_data.json
├── pages/
│   ├── base_page.py
│   ├── login_page.py
│   ├── inventory_page.py
│   ├── cart_page.py
│   └── checkout_page.py
├── tests/
│   ├── test_login.py
│   ├── test_products.py
│   ├── test_cart.py
│   └── test_checkout.py
├── utils/
│   └── config_reader.py
├── reports/
│   └── report.html
├── screenshots/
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
- `base_url`: Target application URL (`https://www.saucedemo.com/`)
- `browser`: `headless` (`true`/`false`), `window_width`, `window_height`, and `explicit_wait_seconds`
- `credentials`: `valid`, `invalid`, and `empty` user objects
- `products`: Product names, expected quantity, and sort dropdown labels
- `checkout`: `valid` and `missing_first_name` customer form inputs
- `expected`: Expected URL fragments, headings, and validation/confirmation messages

To watch tests execute visibly in Chrome without editing JSON, pass `--headed` at the command line.

## 12. How to Execute Tests
Verify test discovery:
```powershell
.\venv\Scripts\pytest --collect-only -v
```
Run all tests (headless by default):
```powershell
.\venv\Scripts\pytest -v
```
Run all tests in a visible Chrome window:
```powershell
.\venv\Scripts\pytest -v --headed
```

## 13. How to Generate Reports
Run Pytest with `pytest-html` to generate a self-contained report in `reports/report.html`:
```powershell
.\venv\Scripts\pytest -v --html=reports/report.html --self-contained-html
```
If any test fails, a unique timestamped PNG screenshot is saved in `screenshots/` and embedded into `reports/report.html`.

## 13.1 AI-Powered Natural Language Web Application Testing Agent
In addition to the 12-case SauceDemo Pytest suite, this project includes an **AI-Powered Natural Language Web Application Testing Agent** (`agent/` + `dashboard/`).

### LLM API Configuration (Environment Variables)
The natural-language planner (`agent/planner.py`) supports any OpenAI-compatible chat-completions API provider via environment variables (never exposed to the frontend):
- `LLM_API_KEY` (or `OPENAI_API_KEY` / `GEMINI_API_KEY`) — Your API key
- `LLM_BASE_URL` — Optional endpoint URL (defaults to `https://api.openai.com/v1/chat/completions`)
- `LLM_MODEL` — Optional model name (defaults to `gpt-4o-mini`)

If no API key is configured, the planner uses a **clearly labeled rule-based fallback** (`planner_mode: "rule_based_fallback"`) for common web testing patterns (duplicate email registration, empty form submission, invalid login/password validation, and general page inspection).

### Starting the Demo Target App & AI Testing Agent
Run the unified launcher script from the project root directory to start both servers, poll until both respond `HTTP 200`, and open both URLs in Google Chrome:
```powershell
powershell -ExecutionPolicy Bypass -File .\start_project.ps1
```
Press `Ctrl+C` in the terminal to stop both servers cleanly.

Or start them manually in separate terminals:
1. Start the local demo registration website (port `3000`):
   ```powershell
   .\venv\Scripts\python -m uvicorn demo_app.server:app --host 127.0.0.1 --port 3000
   ```
2. Start the AI Web Testing Agent dashboard (port `8000`):
   ```powershell
   .\venv\Scripts\python -m uvicorn dashboard.app:app --reload
   ```
3. Open `http://127.0.0.1:8000` in Chrome, enter a Target Website URL, Natural Language Test Prompt, Expected Result, and Test Data JSON, then click **GENERATE TEST PLAN** or **EXECUTE TEST**.

### AI Agent API Endpoints
- `POST /api/plan` — Converts a plain-English prompt into a Pydantic-validated `TestPlan` of restricted safe browser actions
- `POST /api/execute` — Launches a real Chrome WebDriver execution in the background
- `GET /api/execution/{execution_id}` — Returns live execution status, steps, assertions, and verdict (`PASS` / `FAIL` / `ERROR` / `BLOCKED`)
- `GET /api/execution/{execution_id}/stream` — Server-Sent Events (SSE) stream for live UI updates
- `GET /api/execution/{execution_id}/logs` — Returns structured browser logs (with password fields masked)
- `GET /api/execution/{execution_id}/screenshots` — Returns captured PNG screenshots
- `GET /api/history` — Returns persisted execution history (`reports/agent_history.json`)

## 14. Test Case Descriptions
- **TC01 (`test_tc01_login_with_valid_credentials`):** Logs in with valid credentials and verifies navigation to `inventory.html` and the `Products` heading.
- **TC02 (`test_tc02_login_with_invalid_credentials`):** Submits invalid credentials and verifies the authentication error message.
- **TC03 (`test_tc03_login_with_empty_credentials`):** Submits empty credentials and verifies the required-username error message.
- **TC04 (`test_tc04_verify_navigation_to_products_page`):** Logs in and verifies the products page URL, heading, and non-empty product list.
- **TC05 (`test_tc05_sort_products_by_price_low_to_high`):** Selects `Price (low to high)` and verifies displayed prices are sorted ascending.
- **TC06 (`test_tc06_add_product_to_cart_and_validate_count`):** Adds a product and verifies the cart badge increments from `0` to `1`.
- **TC07 (`test_tc07_remove_product_from_shopping_cart`):** Adds a product, opens the cart, removes it, and verifies the cart is empty and badge count is `0`.
- **TC08 (`test_tc08_verify_selected_products_and_quantities_in_cart`):** Adds two products, opens the cart, and verifies both product names and quantities (`1`).
- **TC09 (`test_tc09_proceed_to_checkout_with_valid_data`):** Adds a product, proceeds to checkout, enters valid customer details, and verifies navigation to `Checkout: Overview`.
- **TC10 (`test_tc10_checkout_validation_when_required_data_missing`):** Submits checkout info with a missing First Name and verifies the required-field error.
- **TC11 (`test_tc11_complete_checkout_and_verify_order_confirmation`):** Completes checkout and verifies `Thank you for your order!` and the dispatch confirmation message.
- **TC12 (`test_tc12_logout_and_verify_login_page_navigation`):** Logs out via the sidebar menu and verifies return to the login page.

## 15. Expected and Actual Results
During actual execution of `.\venv\Scripts\pytest -v --html=reports/report.html --self-contained-html`, all **12 out of 12** tests passed in **73.00s (0:01:12)**. See [test_results.md](test_results.md) for the full per-case table.

## 16. Limitations
- Requires internet access to reach `https://www.saucedemo.com/`.
- Tests depend on SauceDemo's current DOM `data-test` attributes and demo product catalog.
- Tests run sequentially in a single Chrome process per test (~6 seconds per test).

## 17. Future Enhancements
- Parallel execution with `pytest-xdist` to reduce total runtime.
- Cross-browser support (Edge, Firefox) configurable through `config/test_data.json`.
- CI/CD integration (GitHub Actions) to run the suite automatically on commits.

## 18. Conclusion
The framework demonstrates a clean, maintainable, and beginner-friendly Selenium + Pytest automation solution using externalized JSON test data, the Page Object Model, explicit waits, and automated HTML reporting.

## Assignment Guideline Mapping
- **External Data Requirement:** Satisfied via `config/test_data.json` and `utils/config_reader.py`; zero hardcoded inputs or expected strings in `tests/`.
- **Page Object Model:** Satisfied via `pages/base_page.py`, `login_page.py`, `inventory_page.py`, `cart_page.py`, and `checkout_page.py`.
- **Browser Management:** Satisfied via `conftest.py` (`driver` fixture with Selenium Manager and safe `quit()` teardown).
- **Real Assertions & Reporting:** Satisfied via explicit Pytest assertions, `pytest-html` output in `reports/report.html`, failure screenshot hook in `screenshots/`, and `test_results.md`.
