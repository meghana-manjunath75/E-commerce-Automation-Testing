# Project Handover Document

**Project:** Morrow Market / VerityQA E-Commerce Automation Testing

**Repository:** https://github.com/meghana-manjunath75/E-commerce-Automation-Testing

**Handover scope:** Complete local demo storefront, Selenium/pytest regression framework, presentation demo, FastAPI testing dashboard, optional AI testing agent, reports, and historical evidence.

## 1. Project Introduction

### 1.1 Project title

**Automated E-Commerce Website Testing Using Selenium, Pytest, and FastAPI**

The repository implements a project named **Morrow Market** for the application under test and **VerityQA** for the web-based testing dashboard.

### 1.2 Project overview

This is a local, browser-based software testing mini-project. It contains:

- A FastAPI e-commerce demo named Morrow Market.
- Selenium WebDriver tests executed through Pytest.
- A Page Object Model for maintainable browser interaction.
- External JSON test data.
- A FastAPI dashboard that discovers and runs tests.
- A 15-step visible browser presentation journey.
- HTML, JSON, and Excel reports.
- Screenshots for failed tests and AI-agent executions.
- An optional natural-language testing agent with an allow-listed browser action plan.

The primary test target is local:

```text
http://127.0.0.1:3000
```

The dashboard runs at:

```text
http://127.0.0.1:8000
```

### 1.3 Background

E-commerce workflows involve repeated authentication, catalogue, cart, checkout, and session operations. Manual testing is slow and inconsistent. The project demonstrates automated regression testing by using real Chrome browser interactions, assertions, reusable page objects, and evidence-producing reports.

### 1.4 Problem statement

The project addresses:

- Repetitive manual verification of shopping workflows.
- Difficulty maintaining browser locators inside test scripts.
- Hardcoded credentials and expected values.
- Lack of clear, repeatable execution evidence.
- Slow or inconsistent setup and teardown of browser tests.

### 1.5 Proposed solution

The implementation separates:

1. Demo application in `demo_app/`.
2. Browser locators/actions in `pages/`.
3. Test scenarios in `tests/`.
4. Reusable scenario assertions in `utils/storefront_scenarios.py`.
5. Session and reporting configuration in `conftest.py`.
6. Test data in `config/test_data.json`.
7. Dashboard execution and history in `dashboard/`.

### 1.6 Project objectives

- Develop a browser-testable local e-commerce website.
- Automate 13 independent Morrow Market regression cases.
- Demonstrate a continuous 15-step presentation journey.
- Apply the Page Object Model.
- Externalize test data and expected values in JSON.
- Capture screenshots and generate HTML/JSON/Excel evidence.
- Provide a dashboard for discovery, execution, monitoring, and report access.
- Explore natural-language browser testing using a restricted AI/rule-based plan.

### 1.7 Scope

**Implemented and tested:**

- Registration and repeat-safe unique email generation.
- Valid, invalid, and empty login.
- Logout.
- Catalogue browsing, search, filtering, and sorting.
- Product details and wishlist toggle.
- Cart add/remove, quantity update, subtotal, shipping, and total.
- Checkout validation, review, and confirmation.
- In-memory sessions and accounts.
- Independent and continuous test execution.
- Historical dashboard runs.

**Explicitly not implemented:**

- Real payments or card processing.
- Real order fulfillment or delivery.
- Persistent database-backed customer accounts.
- External inventory or external payment systems.

### 1.8 Expected outcomes

The project demonstrates that important browser workflows can be:

- Executed repeatedly against a local application.
- Maintained through page objects and external data.
- Checked with Selenium assertions and expected UI values.
- Monitored from a browser dashboard.
- Reported as pass/fail evidence with screenshots.

## 2. Technology Stack

| Technology | Actual use | Why it is used |
|---|---|---|
| Python | Main implementation language | Provides Selenium, Pytest, FastAPI, JSON, subprocess, and reporting support |
| Selenium WebDriver | Browser automation | Clicks controls, fills forms, reads UI text, navigates pages, and performs assertions in Chrome |
| Pytest | Test runner and lifecycle hooks | Discovers and executes test functions, manages fixtures, and produces reports |
| pytest-html | HTML reporting | Produces self-contained reports at `reports/report.html` and validation reports |
| FastAPI | Demo store and dashboard backend | Provides HTTP routes for storefront pages and REST/SSE dashboard APIs |
| Uvicorn | ASGI server | Runs both FastAPI applications |
| Chrome | Real browser target | Executes tests visibly or headlessly |
| Selenium Manager | ChromeDriver resolution | Selenium 4 resolves an appropriate local driver automatically where available |
| HTML | Storefront and dashboard markup | Renders server-side demo pages and the VerityQA interface |
| CSS | Responsive styling | Styles Morrow Market and the VerityQA dashboard |
| JavaScript | Dashboard interactivity | Calls APIs, consumes SSE, filters tables, polls test runs, and renders histories |
| JSON | Configuration, API results, history | Stores test data and structured execution information |
| openpyxl | Excel export | Creates `reports/test_cases_results.xlsx` |
| Pydantic | AI plan validation | Restricts generated browser actions to validated action types |
| Git/GitHub | Version control and hosting | Maintains source history and repository collaboration |

`requirements.txt` contains Selenium, Pytest, pytest-html, FastAPI, Uvicorn, and openpyxl. HTML, CSS, and JavaScript are direct static application assets rather than Node/React dependencies. The repository contains package-lock files, but no Node build or npm script is part of the implemented run process.

## 3. System Architecture

### 3.1 Overall architecture

```mermaid
flowchart TB
    User[Teammate / Examiner] --> DemoUI[Morrow Market Browser UI]
    User --> DashboardUI[VerityQA Dashboard]

    subgraph LocalDemo["Local Demo Application - Port 3000"]
        DemoFastAPI[demo_app/server.py FastAPI]
        DemoHTML[Server-rendered HTML]
        DemoCSSJS[demo_app/static CSS and JavaScript]
        DemoState[In-memory sessions and accounts]
        DemoFastAPI --> DemoHTML
        DemoHTML --> DemoCSSJS
        DemoFastAPI --> DemoState
    end

    subgraph SeleniumSuite["Pytest Selenium Framework"]
        Pytest[Pytest]
        Fixtures[conftest.py fixtures]
        Tests[tests/test_*.py]
        DemoJourney[demo_mode/test_journey.py]
        Scenarios[utils/storefront_scenarios.py]
        POM[pages/*.py]
        Config[config/test_data.json]
        Reports[JSON, Excel, HTML, screenshots]
        Pytest --> Fixtures
        Pytest --> Tests
        Pytest --> DemoJourney
        Tests --> Scenarios
        DemoJourney --> Scenarios
        Scenarios --> POM
        Fixtures --> Config
        Fixtures --> Chrome
        POM --> Chrome
        Pytest --> Reports
    end

    subgraph Dashboard["VerityQA Dashboard - Port 8000"]
        DashboardFastAPI[dashboard/app.py FastAPI]
        APIRoutes[dashboard/api/routes.py]
        Discovery[dashboard/services/test_discovery.py]
        Runner[dashboard/services/test_runner.py]
        Frontend[HTML + CSS + JavaScript]
        DashboardFastAPI --> APIRoutes
        APIRoutes --> Discovery
        APIRoutes --> Runner
        Frontend --> APIRoutes
        Runner --> Pytest
    end

    subgraph AIAgent["Optional Prompt-Driven Agent"]
        Planner[agent/planner.py]
        Schema[agent/schemas.py Pydantic]
        Engine[agent/browser_engine.py]
        AgentService[agent/execution_service.py]
        APIRoutes --> Planner
        Planner --> Schema
        APIRoutes --> AgentService
        AgentService --> Engine
        Engine --> Chrome
        Engine --> AgentReports
    end

    Chrome[Google Chrome]
    Chrome --> DemoFastAPI
    DashboardUI --> Frontend
    AgentReports[reports/agent_runs and screenshots/agent]
```

### 3.2 Demo frontend

The demo frontend is server-rendered HTML generated inside `demo_app/server.py`, with static styling and JavaScript under `demo_app/static/`.

Morrow Market stores browser state using a `demo_session` HTTP cookie and server-side `SESSIONS`. Accounts, wishlist data, cart quantities, coupons, checkout details, and order state are in memory and reset when the server restarts.

### 3.3 Demo backend

`demo_app/server.py` is a FastAPI application mounted with static files. It defines routes for:

- `/`, `/login`, `/register`, `/logout`
- `/inventory.html`, `/product/{slug}`
- `/cart.html`, cart add/remove/quantity endpoints
- `/checkout-step-one.html`, `/checkout-step-two.html`, `/checkout-complete.html`
- wishlist, coupon, profile, forgot-password, FAQ, and reset

### 3.4 Selenium communication

Selenium creates a Chrome session in `conftest.py`. Page objects call WebDriver methods, `WebDriverWait`, and Selenium locator strategies. Chrome navigates to the FastAPI demo. Selenium reads UI elements and performs actions; FastAPI reads form data and returns HTML or redirects.

### 3.5 Pytest execution

Pytest:

1. Loads test data through `test_data`.
2. Starts one session-scoped Chrome session.
3. Creates a clean login-page browser state for each independent test.
4. Calls test functions and `utils/storefront_scenarios.py` workflows.
5. Page objects interact with the demo.
6. Assertions determine pass/fail.
7. Hooks export JSON/Excel and capture failure screenshots.

The session-scoped Chrome fixture means independent tests share a browser process but reset navigation/cookies per test. The presentation fixture intentionally preserves one browser session across ordered demo steps.

### 3.6 Dashboard interaction

The dashboard:

1. Discovers test functions by parsing Python source with `ast`.
2. Starts Pytest as a background subprocess.
3. Sets `DASHBOARD_RESULTS_FILE` and `DASHBOARD_SCREENSHOTS_DIR`.
4. Reads live result JSON and polls status through REST.
5. Opens HTML reports and screenshots through FastAPI routes.
6. Persists run summaries in `reports/history.json`.

The frontend is a single-page interface implemented in `dashboard/templates/index.html`, `dashboard/static/css/styles.css`, and `dashboard/static/js/app.js`.

### 3.7 Report generation

- pytest-html creates self-contained HTML reports.
- `utils/report_exporter.py` creates `test-results/latest.json`.
- The same exporter creates `reports/test_cases_results.xlsx`.
- `conftest.py` creates failure screenshots.
- Dashboard runs copy evidence to `reports/runs/<run_id>/` and `screenshots/runs/<run_id>/`.

### 3.8 Testing workflow diagram

```mermaid
sequenceDiagram
    participant User
    participant Dashboard
    participant Runner
    participant Pytest
    participant Chrome
    participant Store
    participant Reports

    User->>Dashboard: Open / or click Run
    Dashboard->>Runner: POST /api/run-tests
    Runner->>Pytest: Start subprocess
    Pytest->>Chrome: Create WebDriver session
    Chrome->>Store: Navigate and submit forms
    Store-->>Chrome: Render HTML/redirect
    Chrome-->>Pytest: Element text, URL, assertions
    Pytest->>Reports: Screenshots, HTML, JSON, Excel
    Runner-->>Dashboard: Live status/results
    Dashboard-->>User: Counts, steps, errors, reports
```

## 4. Folder Structure

| Path | Purpose |
|---|---|
| `demo_app/server.py` | FastAPI Morrow Market implementation and in-memory state |
| `demo_app/static/app.js` | Storefront browser-side interactions |
| `demo_app/static/styles.css` | Storefront responsive styling |
| `dashboard/app.py` | FastAPI dashboard application entry point |
| `dashboard/api/routes.py` | REST/SSE API endpoints |
| `dashboard/services/test_discovery.py` | AST-based test discovery for `tests/test_*.py` |
| `dashboard/services/test_runner.py` | Background Pytest subprocess, status, history |
| `dashboard/templates/index.html` | VerityQA dashboard markup |
| `dashboard/static/css/styles.css` | Dashboard styling |
| `dashboard/static/js/app.js` | Dashboard state, API calls, polling, SSE, reporting |
| `pages/base_page.py` | Shared explicit waits, clicks, typing, text, and demo pacing |
| `pages/home_page.py` | Homepage hero |
| `pages/registration_page.py` | Registration form and success/error feedback |
| `pages/login_page.py` | Sign-in form |
| `pages/inventory_page.py` | Catalogue, search, filter, sort, details, cart badge, logout |
| `pages/product_page.py` | Product details and wishlist |
| `pages/cart_page.py` | Cart items, quantities, remove, totals, checkout |
| `pages/checkout_page.py` | Checkout form, overview, confirmation |
| `tests/test_login.py` | TC01, TC02, TC03, TC12 |
| `tests/test_products.py` | TC04, TC05 |
| `tests/test_cart.py` | TC06, TC07, TC08 |
| `tests/test_checkout.py` | TC09, TC10, TC11 |
| `tests/test_registration.py` | TC13 |
| `demo_mode/test_journey.py` | 15 ordered presentation steps |
| `config/test_data.json` | URLs, credentials, products, checkout values, expected text |
| `utils/config_reader.py` | Loads and returns external JSON |
| `utils/storefront_scenarios.py` | Reusable scenario implementations shared by tests and demo |
| `utils/report_exporter.py` | JSON and Excel exports |
| `agent/` | Optional natural-language planning and dynamic browser execution |
| `conftest.py` | Chrome fixtures, CLI options, screenshots, JSON/Excel hooks |
| `pytest.ini` | Test discovery from `tests/` |
| `run_tests.py` | Fast headless Pytest wrapper |
| `run_demo.py` | Visible paced Pytest wrapper |
| `start_project.ps1` | Starts the demo app and dashboard and opens Chrome |
| `reports/` | HTML reports, run histories, JSON, Excel, server logs |
| `screenshots/` | Failure and agent screenshots |
| `test-results/latest.json` | Latest structured 13-case Pytest result |
| `test_results.md` | Verified execution summary |
| `README.md` | User-facing setup and run guide |
| `PROJECT_CONTEXT.md` | Project statement and high-level context |
| `ARCHITECTURE.md` | Architecture/development notes; some sections are older than current source |
| `IMPLEMENTATION.md` | Implementation verification notes; some sections describe earlier 12-case/SauceDemo material |

Important repository note: `ARCHITECTURE.md`, `IMPLEMENTATION.md`, and some README text contain stale references to 12 SauceDemo cases or older routes. The executable source, current test files, and generated reports show the current 13-case local Morrow Market suite.

## 5. Website Functionality

### 5.1 Registration

**Implemented in:** `demo_app/server.py` (`get_register`, `post_register`), `pages/registration_page.py`, `utils/storefront_scenarios.py` (`create_registration_account`)

The registration form collects name, email, password, and confirm password. The server requires all fields, validates password length, checks password equality, and rejects duplicate normalized emails with HTTP 409. Success is displayed in the registration page. Presentation mode creates a UUID-based unique email so repeated runs remain repeat-safe.

### 5.2 Login

**Implemented in:** `demo_app/server.py` (`get_login`, `post_login`), `pages/login_page.py`

Valid credentials are `standard_user / secret_sauce`; registered accounts are also accepted. Empty username returns “Username is required.” Invalid credentials return “Username and password do not match any user in this service.”

### 5.3 Product browsing

**Implemented in:** `demo_app/server.py` (`inventory`, `product_detail`), `pages/inventory_page.py`, `pages/product_page.py`

The catalogue lists products with category, price, rating, and add/remove actions. Product detail pages show name, description, price, stock status, quantity, and wishlist state.

### 5.4 Search

The inventory route accepts `q`, matching product name or description. The `InventoryPage.search_products()` method types the search term and submits the search form.

### 5.5 Sorting

The inventory route supports name and price sort options. `InventoryPage.sort_by_visible_text()` selects “Price: Low to High,” then waits for the URL and product elements to update.

### 5.6 Filtering

The presentation journey additionally applies category and maximum-price filters through `InventoryPage.filter_and_sort()`. Configured evidence expects Accessories under $75 to return Orbit Insulated Bottle and Sunrise Sunglasses, sorted low to high.

### 5.7 Shopping cart

**Implemented in:** `demo_app/server.py` (`add_to_cart`, `remove_from_cart`, `update_cart_quantity`, `cart_page`), `pages/cart_page.py`

The cart supports add, remove, quantity increase/decrease, discount coupon application, subtotal, shipping, and final total. The cart is tied to the browser session.

### 5.8 Quantity updates

Cart quantity controls call `/cart/quantity/{slug}/{delta}`. Quantity cannot be below zero or above ten. The page recalculates line totals and order summary.

### 5.9 Checkout

Checkout requires login and at least one cart item. The customer form collects first name, last name, address, postal code, city, email, and a demo payment selection. Missing required values produce visible server validation.

### 5.10 Order confirmation

After the overview is submitted, the server clears the cart and sets `order_complete=True`. The confirmation page displays “Thank you for your order!” and “Your order has been dispatched.”

### 5.11 Logout

Logout clears the session's username, cart, wishlist, coupon, and remember setting, then redirects to `/login`.

## 6. Automation Testing Framework

### 6.1 Selenium setup

`conftest.py` creates Chrome with:

- Selenium Manager/`webdriver.Chrome(options=options)`
- Configurable window dimensions
- Optional headless mode
- Disabled notifications and password manager features
- `page_load_strategy="none"` for the demo fixture

The browser is session-scoped. `_chrome_session` closes Chrome in fixture teardown.

### 6.2 Pytest configuration

`pytest.ini`:

- Discovers tests under `tests/`
- Discovers files named `test_*.py`
- Discovers functions beginning `test_`

The suite is independent of test order. The presentation file is outside `tests/` and is therefore not included in normal suite discovery.

### 6.3 Fixtures

| Fixture | Scope | Responsibility |
|---|---|---|
| `test_data` | session | Loads `config/test_data.json` once |
| `_chrome_session` | session | Creates/closes shared Chrome |
| `driver` | function | Resets cookies/navigation and provides clean login state |
| `authenticated_driver` | function | Logs in before a shopping-focused test |
| `demo_driver` | function | Keeps the presentation browser and demo state continuous |

Custom CLI options include `--headed`, `--demo`, `--typing-ms`, `--pause-ms`, `--page-pause-ms`, `--result-hold-ms`, and `--hold-ms`.

### 6.4 Page Object Model

Page objects isolate locators and browser actions:

- `BasePage`: waiting and shared interactions.
- `LoginPage`: sign-in.
- `RegistrationPage`: account creation.
- `InventoryPage`: catalogue/search/filter/sort/cart/logout.
- `ProductPage`: details/wishlist.
- `CartPage`: bag items/quantity/totals.
- `CheckoutPage`: delivery, review, finish, confirmation.

### 6.5 Locators and reusable methods

The project uses IDs, CSS selectors, XPath, and HTML attributes such as `data-test`. `BasePage` uses `WebDriverWait` and ignored stale-element exceptions. Shared methods include `wait_for_visible`, `wait_for_clickable`, `click`, `type_text`, `get_text`, `is_visible`, `get_current_url`, and `get_page_title`.

### 6.6 Assertions

Tests assert URLs, headings, messages, product names/prices, cart quantities, totals, and browser state. Example: TC11 waits for `/checkout-complete.html`, then asserts the heading and dispatched message.

### 6.7 Error handling

Chrome startup failures call `pytest.fail`. WebDriver waits treat timeout and missing elements as failures. Test setup/navigation failures are recorded. Dashboard state distinguishes passed, failed, skipped, running, pending, and error.

### 6.8 Screenshot capture

The `pytest_runtest_makereport` hook saves timestamped PNG files for setup/call failures in `screenshots/` or the active dashboard run directory. pytest-html embeds the image into reports.

## 7. Complete Independent Test Case Documentation

The following is based on the 13 Pytest functions in `tests/` and `utils/storefront_scenarios.py`.

| ID | Test name | Objective | Preconditions | Main steps / test data | Expected result | Validation performed |
|---|---|---|---|---|---|---|
| TC01 | `test_tc01_valid_user_login` | Verify valid sign-in | Browser at `/login` | Enter `standard_user` / masked password; click sign-in | `/inventory.html` and `Products` heading | URL contains inventory fragment; heading equals Products |
| TC02 | `test_tc02_invalid_login_credentials` | Verify invalid credential rejection | Browser at `/login` | Enter `invalid_user` / `wrong_password`; submit | Error message is displayed | Message contains configured invalid-login text |
| TC03 | `test_tc03_empty_login_credentials` | Verify empty credential rejection | Browser at `/login` | Submit without inputs | “Username is required” | Error text equals/contains configured message |
| TC04 | `test_tc04_navigate_to_products_page` | Verify catalogue navigation | Authenticated session | Open catalogue/navigation | Products heading and catalogue visible | URL, heading, and product count > 0 |
| TC05 | `test_tc05_sort_products_by_price_low_to_high` | Verify ascending price sort | Authenticated session on catalogue | Select `Price: Low to High` | Prices displayed ascending | Returned price list equals `sorted(prices)` |
| TC06 | `test_tc06_add_product_to_cart_and_validate_count` | Verify add-to-cart | Authenticated, empty cart | Add `Aster Everyday Backpack` | Badge increases to 1 | Initial badge 0 and final badge 1 |
| TC07 | `test_tc07_remove_product_from_cart` | Verify cart removal | Empty cart setup, then add one product | Add backpack; open bag; remove it | Empty cart and badge 0 | Item list empty; heading is Your Cart; badge 0 |
| TC08 | `test_tc08_verify_selected_products_and_quantities` | Verify multiple cart items | Empty cart setup | Add backpack and Orbit Insulated Bottle | Both appear with quantity 1 | Set of `(name, quantity)` equals expected pair |
| TC09 | `test_tc09_proceed_to_checkout_with_valid_data` | Verify valid checkout progression | Product in cart | Fill valid customer fields and continue | Reach Checkout Overview | URL and overview heading |
| TC10 | `test_tc10_checkout_validation_when_required_data_is_missing` | Verify required checkout validation | Product in cart | Leave first name empty; submit | “Error: First Name is required” | Validation text is present |
| TC11 | `test_tc11_complete_checkout_and_verify_order_confirmation` | Verify order completion | Valid details and cart item | Continue to overview and finish | Confirmation heading/message | URL fragment, complete header, complete text |
| TC12 | `test_tc12_logout_and_verify_login_page` | Verify logout | Signed-in user | Open account menu and sign out | Return to `/login` | Login button visible |
| TC13 | `test_tc13_new_user_registration` | Verify repeat-safe registration | Browser at `/register` | Empty validation, unique account registration, sign-in | Success and authenticated catalogue | Required-field validation, success text, and sign-in |

**Verified status:** The checked-in `test-results/latest.json` records 13 passed, 0 failed, 0 errors, 0 skipped, generated at 2026-12-14T10:51:10.750169+00:00. `reports/validation_13_case.html` also displays 13 passed.

## 8. Testing Dashboard

### 8.1 Purpose

VerityQA provides a visual control surface for:

- Project information
- Test discovery
- Full suite runs
- Single-test runs
- Presentation demo
- Live test status
- Execution history
- HTML reports
- Screenshots
- Optional prompt-driven agent execution

### 8.2 Interface

The dashboard sections are:

- Overview
- AI Testing Agent
- Test Runner
- Test Cases
- Execution History
- Reports
- Settings

It supports responsive layout and light/dark theme preference.

### 8.3 Discovery

`discover_test_cases()` parses test files using Python's `ast` module. It extracts test function names, docstrings, relative modules, IDs, and node IDs. The independent suite discovers 13 cases; demo discovery supports the 15 `demo_mode/test_journey.py` functions.

### 8.4 Controls

The dashboard can:

- Run the full independent suite.
- Run the presentation demo.
- Run an individual independent test.
- Poll and display live test status.
- Display current action and expected/actual result.
- Open run reports and failure screenshots.

It rejects concurrent suite/agent execution with HTTP 409.

### 8.5 API routes

Pytest/dashboard routes include:

- `GET /api/project`
- `GET /api/test-cases`
- `POST /api/run-tests`
- `GET /api/test-runs/{run_id}`
- `GET /api/test-runs/{run_id}/report`
- `GET /api/test-runs/{run_id}/screenshots`
- `GET /api/test-runs/history`
- `GET /api/latest-results`

Agent routes include planning, execution, live status/SSE, logs, screenshots, report access, and history.

### 8.6 Frontend behavior

`app.js` loads project/case/latest data, renders filters and tables, polls runs every 1.2 seconds, consumes agent SSE updates every 0.8 seconds, restores persisted reports, and opens evidence in new tabs.

### 8.7 Result display

The runner shows:

- Running/passed/failed/skipped counts
- Progress and duration
- Current test
- Current action
- Expected and actual result
- Error text
- Failure screenshot links

### 8.8 Execution history

Suite summaries are stored in `reports/history.json`. Agent summaries are stored in `reports/agent_history.json`. The UI combines both sources sorted by timestamp.

### 8.9 User operation

1. Start both servers with `start_project.ps1`.
2. Open `http://127.0.0.1:8000`.
3. Open Overview for project health.
4. Open Test Cases to inspect discovered cases.
5. Open Test Runner.
6. Click Run full regression suite or Run presentation demo.
7. Monitor live status.
8. Open the HTML report or screenshot links.
9. Open Reports or Execution History for older runs.

## 9. Continuous Demo Journey

### 9.1 Implementation

`demo_mode/test_journey.py` contains 15 ordered tests. It is separate from the independent suite because it deliberately:

- Reuses one Chrome session.
- Reuses application/cart/session state.
- Demonstrates registration, logout, login, and shopping as one story.
- Applies configured character/action/navigation/result pacing.
- Prints step actions and holds browser results in visible Chrome.

### 9.2 Exact 15-step sequence

| Step | ID | Demonstrated behavior |
|---|---|---|
| 1 | TC13 | Submit required-field validation, register a unique account, and show success |
| 2 | TC01 | Sign in with the newly created account |
| 3 | TC12 | Sign out |
| 4 | SHOP01 | Open the homepage and sign in once for shopping |
| 5 | SHOP02 | Browse the product catalogue |
| 6 | SHOP03 | Search for “backpack” |
| 7 | SHOP04 | Filter Accessories under $75 and sort low to high |
| 8 | SHOP05 | Open Aster Everyday Backpack details and toggle wishlist |
| 9 | SHOP06 | Add the backpack to bag |
| 10 | SHOP07 | Add Orbit Insulated Bottle and open bag |
| 11 | SHOP08 | Increase backpack quantity to 2 and verify totals |
| 12 | SHOP09 | Remove bottle and verify backpack quantity and totals |
| 13 | SHOP10 | Submit missing checkout first name and show validation |
| 14 | SHOP11 | Fill valid delivery details and review order |
| 15 | SHOP12 | Place demo order and verify confirmation |

### 9.3 Differences from independent tests

- Independent tests run in function-reset browser state and do not preserve a cart or account by design.
- The presentation journey shares `_chrome_session` and demo state.
- Demo pacing is active and character typing pauses are applied.
- Normal Pytest suite excludes `demo_mode/test_journey.py` because `pytest.ini` has `testpaths = tests`.

### 9.4 Browser behavior

The fixture opens the homepage, disables presentation sleeps outside `--demo`, optionally types character by character, pauses after actions/navigation, and holds each result. Password entry is masked in terminal and dashboard step logs.

### 9.5 Start and execute

Start the demo store before Selenium:

```powershell
.\venv\Scripts\python -m uvicorn demo_app.server:app --host 127.0.0.1 --port 3000
```

Run the presentation in visible Chrome:

```powershell
.\venv\Scripts\python -m pytest -v --headed --demo demo_mode\test_journey.py
```

Run with explicit pacing:

```powershell
.\venv\Scripts\python -m pytest -v --headed --demo --typing-ms=80 --pause-ms=1000 --page-pause-ms=1200 --result-hold-ms=2000 demo_mode\test_journey.py
```

Run through the dashboard with **Run presentation demo**. This causes `TestRunManager` to add `--demo demo_mode/test_journey.py`.

## 10. Test Reports and Evidence

### 10.1 HTML reports

- `reports/report.html`: current/last standard report target.
- `reports/validation_13_case.html`: verified 13-case independent report, 13 passed.
- `reports/validation_presentation_demo.html`: verified 15-step presentation report, 15 passed.
- `reports/runs/<run_id>/report.html`: dashboard run reports.
- `reports/agent_runs/<execution_id>/report.html`: natural-language agent reports.

### 10.2 Excel report

`reports/test_cases_results.xlsx` is generated by `openpyxl`. It contains test ID, description, preconditions, input data, steps, expected result, actual result, assertion, duration, screenshot, and status columns.

### 10.3 JSON execution results

`test-results/latest.json` contains the latest independent run summary and detailed records. The checked-in file records 13 total, 13 passed, 0 failed, 0 errors, 0 skipped.

Dashboard suite runs write `reports/runs/<run_id>/results.json`.

### 10.4 Test history

`reports/history.json` contains historical suite runs. It includes later runs that failed or errored as well as successful runs; it must not be interpreted as a single latest pass.

`reports/agent_history.json` contains natural-language agent summaries. Historical agent results include passes and at least one blocked run.

### 10.5 Failure screenshots

Examples include:

- `screenshots/runs/run_20261212_233841_59915b/`
- `screenshots/FAIL_test_tc07_remove_product_from_shopping_cart_20261206_164608_064532.png`
- `screenshots/FAIL_test_tc08_verify_selected_products_and_quantities_20261213_234525_471963.png`
- `screenshots/FAIL_test_tc09_update_product_quantity_and_totals_20261213_201808_722364.png`

These are historical evidence; the checked-in latest independent JSON has no failures.

### 10.6 Verified versus historical

| Artifact | Evidence | Interpretation |
|---|---|---|
| `test-results/latest.json` | 13/13 passed | Latest structured independent result stored at handover time |
| `reports/validation_13_case.html` | 13 passed | Dedicated 13-case validation report |
| `reports/validation_presentation_demo.html` | 15 passed | Dedicated 15-step presentation report |
| `test_results.md` | 13 and 15 summaries | Development summary; HTML/JSON confirm independent results |
| `reports/history.json` | Mixed later runs | Historical dashboard runs, including failures/errors |
| `reports/agent_history.json` | Mixed PASS/BLOCKED/PASS | Historical agent evidence, not independent suite evidence |

## 11. How to Install and Run the Project

Run commands from:

```powershell
cd C:\Users\ADMIN\E-commerce_automation
```

### 11.1 Create/activate environment

The repository contains `venv/` and `.venv/`; the launcher is configured for `venv/Scripts/python.exe`. README setup uses `venv`.

```powershell
cd C:\Users\ADMIN\E-commerce_automation
python -m venv venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

### 11.2 Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Or use the virtual environment executable directly:

```powershell
.\venv\Scripts\python -m pip install -r requirements.txt
```

### 11.3 Start demo website

```powershell
.\venv\Scripts\python -m uvicorn demo_app.server:app --host 127.0.0.1 --port 3000
```

Open `http://127.0.0.1:3000/` or `http://127.0.0.1:3000/register`.

### 11.4 Start dashboard

```powershell
.\venv\Scripts\python -m uvicorn dashboard.app:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000`.

### 11.5 Start both with launcher

```powershell
powershell -ExecutionPolicy Bypass -File .\start_project.ps1
```

The launcher stops existing listeners on ports 3000 and 8000, starts both servers, polls readiness, and opens VerityQA in Chrome. Press Ctrl+C to stop.

### 11.6 Run individual cases

The node ID format is `tests/<file>.py::test_<name>`:

```powershell
.\venv\Scripts\python -m pytest -v tests\test_login.py::test_tc01_valid_user_login --headed
.\venv\Scripts\python -m pytest -v tests\test_cart.py::test_tc06_add_product_to_cart_and_validate_count --headed
.\venv\Scripts\python -m pytest -v tests\test_checkout.py::test_tc11_complete_checkout_and_verify_order_confirmation --headed
.\venv\Scripts\python -m pytest -v tests\test_registration.py::test_tc13_new_user_registration --headed
```

Use `-k` for filters:

```powershell
.\venv\Scripts\python -m pytest -v -k "tc01 or tc11" --headed
```

### 11.7 Run all independent cases

Fast headless wrapper:

```powershell
.\venv\Scripts\python run_tests.py
```

Direct Pytest:

```powershell
.\venv\Scripts\python -m pytest -v
```

Visible:

```powershell
.\venv\Scripts\python -m pytest -v --headed
```

With HTML/JSON/Excel reporting:

```powershell
.\venv\Scripts\python -m pytest -v --headed --html=reports/report.html --self-contained-html
```

### 11.8 Run visible independent demo

```powershell
.\venv\Scripts\python run_demo.py
```

Optional pacing:

```powershell
.\venv\Scripts\python run_demo.py --typing-ms 80 --pause-ms 1000 --hold-ms 2000
```

This wrapper runs the independent suite, not `demo_mode/test_journey.py`.

### 11.9 Run continuous demo

```powershell
.\venv\Scripts\python -m pytest -v --headed --demo --typing-ms=80 --pause-ms=1000 --page-pause-ms=1200 --result-hold-ms=2000 demo_mode\test_journey.py
```

### 11.10 View reports

Open HTML reports directly:

```powershell
Start-Process .\reports\report.html
Start-Process .\reports\validation_13_case.html
Start-Process .\reports\validation_presentation_demo.html
Start-Process .\reports\test_cases_results.xlsx
Start-Process .\test-results\latest.json
```

Or open VerityQA and use Reports.

## 12. GitHub and Version Control

The repository URL is:

https://github.com/meghana-manjunath75/E-commerce-Automation-Testing

The active branch in the inspected workspace is `main`, and `origin` is configured to the repository above. The source is organized by application, test, page-object, utility, dashboard, and evidence directories.

Suggested maintenance workflow:

```powershell
git status
git pull origin main
git switch -c feature/<short-description>
git add <changed-files>
git commit -m "Describe the change"
git push -u origin feature/<short-description>
```

The repository may contain generated reports, screenshots, virtual environments, and `__pycache__` artifacts. For maintenance, it is preferable to track source and intentional reports while keeping generated environments/caches out of Git. This handover does not change existing Git files or status.

## 13. Challenges and Solutions

### 13.1 Hardcoding test data

**Challenge:** Credentials and expected UI values should be easy to update.

**Solution:** `config/test_data.json` is loaded by `ConfigReader`; tests consume configuration instead of embedding values.

### 13.2 Repeated browser setup

**Challenge:** Selenium setup should be consistent and should always close.

**Solution:** `_chrome_session` creates Chrome once per suite and closes it in fixture teardown.

### 13.3 Navigation and stale elements

**Challenge:** Fast DOM updates and navigation can produce flaky element lookup.

**Solution:** `BasePage` uses explicit `WebDriverWait`, checks clickable/visible conditions, ignores stale elements, and waits for URL or element changes.

### 13.4 Maintainability of locators

**Challenge:** Tests become brittle when locators are directly embedded in test functions.

**Solution:** Page Object Model classes own locators and high-level actions.

### 13.5 Repeat registration

**Challenge:** Re-running registration could hit duplicate data.

**Solution:** Presentation mode generates a UUID suffix for the registration email.

### 13.6 Failed test evidence

**Challenge:** Terminal failures do not always show the UI state.

**Solution:** The Pytest hook captures timestamped screenshots and pytest-html embeds them.

### 13.7 Dashboard run concurrency

**Challenge:** Concurrent Pytest subprocesses can conflict on results.

**Solution:** `TestRunManager` and `AgentExecutionService` use locks and return HTTP 409 while another run is active.

### 13.8 Historical stale documentation

**Challenge:** Older architecture files describe SauceDemo and 12 cases while current source uses Morrow Market and 13 independent cases.

**Solution:** This handover distinguishes current executable source/reports from stale documentation and identifies `ARCHITECTURE.md` and `IMPLEMENTATION.md` as older narratives.

## 14. Future Enhancements

These are proposed improvements, not currently implemented features:

- Add a database instead of in-memory demo state.
- Add CI/CD execution with GitHub Actions.
- Add pytest-xdist for parallel test execution.
- Support Firefox and Edge in JSON/browser configuration.
- Add environment-based configuration for ports and URLs.
- Add API tests for FastAPI demo routes.
- Add authentication and role protection to the dashboard.
- Add secrets management instead of environment variables in shell/process usage.
- Improve cross-platform shell scripts for macOS/Linux.
- Add accessibility testing and WCAG checks.
- Add visual regression comparisons.
- Replace static presentation waits with media-player-style recording controls.
- Add persistent tracing for all Selenium interactions.
- Expand the AI agent to planning beyond its currently supported rule patterns.
- Add explicit test baseline status tracking for every historical dashboard run.

## 15. Conclusion

The project demonstrates an integrated software testing platform: a local e-commerce application, a maintainable Selenium/Pytest framework, a continuous visible demo, a FastAPI control dashboard, and multiple report formats. It shows practical separation between test data, page interaction, scenario logic, test execution, and report/evidence storage.

The strongest technical contribution is the combination of browser automation, page objects, Pytest fixtures/hooks, external JSON configuration, and dashboard-controlled execution. The implementation also clearly distinguishes an independent regression suite from a continuous presentation journey.

Results should be presented conservatively: the source and dedicated reports support 13 passing independent cases and 15 passing presentation steps. Later historical dashboard runs include failures/errors and are not evidence that the latest or all historical executions passed.
