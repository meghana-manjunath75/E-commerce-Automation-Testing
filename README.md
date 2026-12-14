# Automated E-Commerce Website Testing Using Selenium

## 1. Project Title
**Morrow Market Demo Store and Selenium Regression Suite**

## 2. Abstract
This project includes a locally hosted, responsive demo storefront and a modular browser-automation framework using Python, Selenium WebDriver, and Pytest. The 13-case independent regression suite targets the local storefront at `http://127.0.0.1:3000/`; test inputs, credentials, registration data, product names, sorting options, checkout details, and expected messages are externalized in JSON. A separate 15-step headed presentation flow demonstrates registration, login/logout, and a continuous shopping journey.

## 3. Problem Statement
Manual regression testing of e-commerce web applications (authentication, catalog sorting, cart state management, checkout validation, and session logout) is repetitive, time-consuming, and error-prone. Hardcoding test data or selectors inside test scripts further reduces maintainability when UI elements or test inputs change.

## 4. Objectives
- Automate end-to-end functional test scenarios for an e-commerce web application using real Chrome browser interactions.
- Separate test logic, page locators, and test data using the Page Object Model and an external JSON data source.
- Reset store state between tests and use explicit synchronization waits in the suite-wide browser session.
- Generate clear execution reports (terminal + self-contained HTML) and capture screenshots automatically on failures.

## 5. Scope
The storefront is an original local demo application, not a payment or fulfillment service. The independent suite covers `TC01`–`TC13`: valid, invalid, and empty login; catalogue navigation and sorting; cart add/remove and contents; checkout progression, validation and completion; logout; and repeat-safe new-user registration.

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
2. **Fixture & Reporting Layer (`conftest.py`):** Manages one Chrome WebDriver session per suite, resets the store between tests, loads session-wide test data, and captures screenshots on test failures.
3. **Demo store (`demo_app/`):** FastAPI routes render the storefront and process sign-in, registration, catalog, wishlist, cart, and demo-checkout actions. CSS and small interaction helpers are in `demo_app/static/`.
4. **Page Object Layer (`pages/`):** `BasePage` provides shared explicit-wait helpers (`WebDriverWait`), while `LoginPage`, `InventoryPage`, `CartPage`, and `CheckoutPage` encapsulate stable storefront selectors and user actions.
5. **Test Layer (`tests/`):** Contains 13 independent Pytest cases. The separate `demo_mode/test_journey.py` reuses one headed browser for the ordered presentation flow.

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
│   ├── test_login.py
│   ├── test_products.py
│   ├── test_cart.py
│   ├── test_checkout.py
│   └── test_registration.py
├── demo_mode/
│   └── test_journey.py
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
- `base_url`: Local storefront home page (`http://127.0.0.1:3000`); tests do not target the VerityQA dashboard or SauceDemo.
- `browser`: `headless` (`true`/`false`), `window_width`, `window_height`, and `explicit_wait_seconds`
- `credentials`: valid and invalid login user objects
- `registration`: name, email prefix/domain, and password used with a per-run unique email
- `products`: Product names, expected quantity, and sort dropdown labels
- `checkout`: `valid` and `missing_first_name` customer form inputs
- `expected`: Expected URL fragments, headings, and validation/confirmation messages

To watch tests execute visibly in Chrome without editing JSON, pass `--headed` at the command line.

## 12. How to Execute Tests
Run the independent 13-case regression suite:
```powershell
.\venv\Scripts\python -m pytest -v --headed
```

Run the ordered presentation demo in visible Chrome:
```powershell
.\venv\Scripts\python -m pytest -v --headed --demo demo_mode\test_journey.py
```

The demo pacing is configurable; defaults are 80 ms per typed character, 1000 ms per action, 1200 ms after navigation, and 2000 ms to hold each result:
```powershell
.\venv\Scripts\python -m pytest -v --headed --demo --typing-ms=80 --pause-ms=1000 --page-pause-ms=1200 --result-hold-ms=2000 demo_mode\test_journey.py
```
The same workflows are available from the dashboard's **Run full regression suite** and **Run presentation demo** buttons.

## 13. How to Generate Reports
Run Pytest with `pytest-html` to generate a self-contained report in `reports/report.html`:
```powershell
.\venv\Scripts\pytest -v --html=reports/report.html --self-contained-html
```
If any test fails, a unique timestamped PNG screenshot is saved in `screenshots/` and embedded into `reports/report.html`.

## 13.1 AI-Powered Natural Language Web Application Testing Agent
In addition to the 13-case local storefront Pytest suite, this project includes an **AI-Powered Natural Language Web Application Testing Agent** (`agent/` + `dashboard/`).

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

## 14. Final 13 Independent Test Cases
| ID | Test file | Coverage |
|---|---|---|
| TC01 | `tests/test_login.py` | Valid user login |
| TC02 | `tests/test_login.py` | Invalid login credentials |
| TC03 | `tests/test_login.py` | Empty login credentials |
| TC04 | `tests/test_products.py` | Navigate to product catalogue |
| TC05 | `tests/test_products.py` | Sort products by price low to high |
| TC06 | `tests/test_cart.py` | Add a product and validate cart count |
| TC07 | `tests/test_cart.py` | Remove product and verify empty cart |
| TC08 | `tests/test_cart.py` | Verify selected products and quantities |
| TC09 | `tests/test_checkout.py` | Proceed to checkout with valid data |
| TC10 | `tests/test_checkout.py` | Validate required checkout fields |
| TC11 | `tests/test_checkout.py` | Complete checkout and verify confirmation |
| TC12 | `tests/test_login.py` | Logout and verify return to login |
| TC13 | `tests/test_registration.py` | Register a unique user and verify sign-in |

## 15. Expected and Actual Results
The independent suite was run in headed Chrome: **13 passed, 0 failed**. The presentation flow was run in headed Chrome: **15 passed, 0 failed**. Both reports were generated at `reports/validation_13_case.html` and `reports/validation_presentation_demo.html`. See [test_results.md](test_results.md) for the exact run summaries.

## 15.1 Presentation Demo Mode
The ordered flow is implemented in `demo_mode/test_journey.py`. It first registers a unique account, signs in with it, and signs out. It then starts a separate shopping journey, signs in once, and reuses the same visible Chrome session through catalogue search/filter/sort, product details, cart changes, checkout validation, and order confirmation.

```powershell
.\venv\Scripts\python -m pytest -v --headed --demo demo_mode\test_journey.py
```

For video recording with the configured defaults:
```powershell
.\venv\Scripts\python -m pytest -v --headed --demo --typing-ms=80 --pause-ms=1000 --page-pause-ms=1200 --result-hold-ms=2000 demo_mode\test_journey.py
```

## 16. Limitations
- Store accounts, cart contents, wishlist, and newsletter subscriptions use in-memory demo state and are cleared when the server restarts.
- Checkout is for browser-testing only: it does not collect card details, process payments, or ship products.
- Product imagery and optional typography are loaded from public CDNs; Selenium assertions do not depend on those resources.
- Independent regression tests run sequentially and reset storefront state between cases. Presentation mode deliberately keeps one visible Chrome session across its ordered account and shopping steps; only that mode applies typing/action/navigation pacing.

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
- **Real Assertions & Reporting:** Satisfied via explicit Pytest assertions, `pytest-html` output in `reports/report.html`, failure screenshot hook in `screenshots/`, and `test_results.md`.
