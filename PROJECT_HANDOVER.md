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
- A visible presentation of the same 12-stage customer journey.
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
4. The primary ordered workflow in `utils/customer_journey.py`.
5. Session and reporting configuration in `conftest.py`.
6. Test data in `config/test_data.json`.
7. Dashboard execution and history in `dashboard/`.

### 1.6 Project objectives

- Develop a browser-testable local e-commerce website.
- Automate one complete 12-stage Morrow Market customer journey.
- Demonstrate that exact journey in one continuous visible browser session.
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
        Tests[tests/customer_journey/test_customer_journey.py]
        DemoJourney[demo_mode/test_journey.py]
        Journey[utils/customer_journey.py]
        POM[pages/*.py]
        Config[config/test_data.json]
        Reports[JSON, Excel, HTML, screenshots]
        Pytest --> Fixtures
        Pytest --> Tests
        Pytest --> DemoJourney
        Tests --> Journey
        DemoJourney --> Journey
        Journey --> POM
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
2. Starts one session-scoped Chrome browser and opens the storefront once.
3. Runs one atomic test, `tests/customer_journey/test_customer_journey.py::test_tc01_to_tc12_customer_journey`.
4. Calls the 12 named page-object workflows in customer order, without clearing cookies or authenticating again.
5. Records each stage independently; a failure stops the sequence and marks later stages skipped.
6. Exports stage-level JSON, Excel and HTML reports, plus failure screenshots.

The legacy independent test modules remain available for focused regression, but `pytest.ini` selects only the atomic customer journey by default. `demo_mode/test_journey.py` calls the same workflow with visible-browser pacing.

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
| `dashboard/services/test_discovery.py` | Ordered TC01-TC12 stage discovery |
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
| `tests/customer_journey/test_customer_journey.py` | One atomic test invoking TC01-TC12 |
| `utils/customer_journey.py` | Shared journey steps, stage metadata, and reporting state |
| `tests/regression/` | Legacy independent regression cases, excluded from default collection |
| `demo_mode/test_journey.py` | Same ordered journey with visible pacing |
| `config/test_data.json` | URLs, credentials, products, checkout values, expected text |
| `utils/config_reader.py` | Loads and returns external JSON |
| `utils/storefront_scenarios.py` | Reusable scenario implementations shared by tests and demo |
| `utils/report_exporter.py` | JSON, Excel, and stage-level HTML exports |
| `agent/` | Optional natural-language planning and dynamic browser execution |
| `conftest.py` | Chrome fixtures, CLI options, screenshots, JSON/Excel hooks |
| `pytest.ini` | Default discovery restricted to `tests/customer_journey/` |
| `run_tests.py` | Fast headless Pytest wrapper |
| `run_demo.py` | Visible paced Pytest wrapper |
| `start_project.ps1` | Starts the demo app and dashboard and opens Chrome |
| `reports/` | HTML reports, run histories, JSON, Excel, server logs |
| `screenshots/` | Failure and agent screenshots |
| `test-results/latest.json` | Latest stage-level results and overall journey outcome |
| `test_results.md` | Verified execution summary |
| `README.md` | User-facing setup and run guide |
| `PROJECT_CONTEXT.md` | Project statement and high-level context |
| `ARCHITECTURE.md` | Architecture/development notes; some sections are older than current source |
| `IMPLEMENTATION.md` | Implementation verification notes; some sections describe earlier 12-case/SauceDemo material |

`ARCHITECTURE.md` and `IMPLEMENTATION.md` contain older historical descriptions. Current default test discovery is the atomic 12-stage customer journey described in this document and in `README.md`.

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

- Default collection is restricted to `tests/customer_journey/`
- Discovers files named `test_*.py`
- Discovers functions beginning `test_`

The primary path is one atomic customer journey; explicit regression runs can target `tests/regression/`. The presentation file is invoked separately by `run_demo.py`.

### 6.3 Fixtures

| Fixture | Scope | Responsibility |
|---|---|---|
| `test_data` | session | Loads `config/test_data.json` once |
| `_chrome_session` | session | Creates/closes shared Chrome |
| `journey_driver` | function | Opens one browser and preserves cookies/session for all journey stages |
| `driver` | function | Provides reset state to explicitly selected legacy regression tests |
| `authenticated_driver` | function | Logs in for explicitly selected legacy shopping regression tests |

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

## 7. Ordered Customer Journey

The only default Pytest case is one stateful end-to-end function. It runs the following helper steps in sequence; later stages do not start if an earlier stage fails.

| ID | Stage | Verified behavior |
|---|---|---|
| TC01 | User Registration | Required/invalid details, password-match validation, unique registration |
| TC02 | User Login | Reject invalid/empty credentials, then perform one successful login with the new account |
| TC03 | Browse Products | Product names, prices, and non-empty catalogue |
| TC04 | Browse by Category | Selected category and matching product categories |
| TC05 | Search Products | Relevant results and no-results behavior |
| TC06 | Sort Products by Price | Ascending and descending order |
| TC07 | Add Products to Cart | Add two products and verify cart count/content |
| TC08 | View and Update Shopping Cart | Product prices, quantity, totals, and item removal |
| TC09 | Proceed to Checkout | Retained cart and entered customer details |
| TC10 | Checkout Validation | Missing-field error, then successful continuation |
| TC11 | Complete Order | Review products, delivery details, total, and confirmation |
| TC12 | Logout | Sign out and verify protected account route redirects to login |

`test-results/latest.json`, `reports/test_cases_results.xlsx`, and `reports/customer_journey_report.html` are generated from actual assertions. A failed stage receives the screenshot and failure reason; stages not reached remain skipped. Historical 13-case reports below are retained as history and do not describe the current suite.

## 8. Testing Dashboard

### 8.1 Purpose

VerityQA provides a visual control surface for:

- Project information
- Test discovery
- Full suite runs
- Stage-level status for the atomic customer journey (individual stage execution is not supported)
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

`discover_test_cases()` exposes the 12 journey stage records from the shared stage definitions, each mapped to the same atomic Pytest test. Dashboard display order is TC01-TC12 for both normal and visible demo runs.

### 8.4 Controls

The dashboard can:

- Run the complete customer journey.
- Run the presentation demo.
- Show per-stage running, passed, failed, or skipped state.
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

The presentation demo is a wrapper around `utils/customer_journey.py`, the same customer journey implementation used by the normal suite. It uses one Chrome instance and one authenticated storefront session. `JourneyReporter` emits each stage as it executes; failed and unreached stages are never reported as passed.

### 9.2 Exact 12-stage sequence

| Step | ID | Demonstrated behavior |
|---|---|---|
| 1 | TC01 | Validate and register a unique account |
| 2 | TC02 | Reject invalid/empty credentials, then log in once with the new account |
| 3 | TC03 | Browse products and verify product information |
| 4 | TC04 | Filter and verify a product category |
| 5 | TC05 | Search for a match and verify no-results behavior |
| 6 | TC06 | Verify ascending and descending price sorting |
| 7 | TC07 | Add two products and verify the cart |
| 8 | TC08 | Update quantity, verify totals, and remove one product |
| 9 | TC09 | Continue from the existing cart and enter customer details |
| 10 | TC10 | Verify missing-field validation and continue |
| 11 | TC11 | Review the order and verify order confirmation |
| 12 | TC12 | Log out and verify protected account pages redirect to login |

### 9.3 Reporting and limits

- The dashboard exposes each stage separately, but stage-level execution is disabled because later stages depend on prior state.
- `test-results/latest.json`, `reports/test_cases_results.xlsx`, and `reports/customer_journey_report.html` contain actual outcomes and per-stage durations.
- The checkout form does not implement delivery-date selection; the journey records this as unsupported rather than simulating it.

### 9.4 Browser behavior

The fixture opens the homepage, disables presentation sleeps outside `--demo`, optionally types character by character, pauses after actions/navigation, and holds each result. Password entry is masked in terminal and dashboard step logs.

### 9.5 Start and execute

Start the demo store before Selenium:

```powershell
.\venv\Scripts\python -m uvicorn demo_app.server:app --host 127.0.0.1 --port 3000
```

Run the same journey in visible Chrome:

```powershell
.\venv\Scripts\python.exe run_demo.py
```

Run with explicit pacing:

```powershell
.\venv\Scripts\python -m pytest -v --headed --demo --typing-ms=80 --pause-ms=1000 --page-pause-ms=1200 --result-hold-ms=2000 demo_mode\test_journey.py
```

Run through the dashboard with **Run presentation demo**. This causes `TestRunManager` to add `--demo demo_mode/test_journey.py`.

## 10. Test Reports and Evidence

### 10.1 HTML reports

- `reports/customer_journey_report.html`: latest TC01-TC12 stage-level outcome, duration, and failure evidence.
- `reports/report.html`: historical raw pytest-html output; the current wrappers do not overwrite it.
- `reports/validation_13_case.html`: verified 13-case independent report, 13 passed.
- `reports/validation_presentation_demo.html`: verified 15-step presentation report, 15 passed.
- `reports/runs/<run_id>/report.html`: dashboard run reports.
- `reports/agent_runs/<execution_id>/report.html`: natural-language agent reports.

### 10.2 Excel report

`reports/test_cases_results.xlsx` is generated by `openpyxl`. It contains test ID, description, preconditions, input data, steps, expected result, actual result, assertion, duration, screenshot, and status columns.

### 10.3 JSON execution results

`test-results/latest.json` contains the latest overall journey result and 12 ordered stage records. Each record includes its actual status, duration, actions, and failure evidence; stages not reached remain skipped.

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

These are historical examples. Current journey failures create a screenshot and attach it to the failed stage and report.

### 10.6 Verified versus historical

| Artifact | Evidence | Interpretation |
|---|---|---|
| `test-results/latest.json` | Current run status | Latest journey outcome; generated by the most recent actual execution |
| `reports/validation_13_case.html` | 13 passed | Dedicated 13-case validation report |
| `reports/validation_presentation_demo.html` | 15 passed | Dedicated 15-step presentation report |
| `test_results.md` | Current journey summary | Current run details; historical runs remain in reports history |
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

### 11.6 Run a focused legacy regression case

Legacy standalone cases are isolated under `tests/regression/` and are not the customer journey. Example:

```powershell
.\.venv\Scripts\python.exe -m pytest -v tests\regression\test_login.py::test_tc02_invalid_login_credentials --headed
```

Do not use a `-k` filter to run part of the stateful customer journey. Dashboard stage-level run buttons are disabled for the same reason.

### 11.7 Run the complete customer journey

Headless Chrome:

```powershell
.\.venv\Scripts\python.exe run_tests.py
```

Direct Pytest:

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

### 11.8 Run the visible customer journey

```powershell
.\.venv\Scripts\python.exe run_demo.py
```

Optional pacing:

```powershell
.\.venv\Scripts\python.exe run_demo.py --typing-ms 80 --pause-ms 1000 --page-pause-ms 1200 --result-hold-ms 1500 --hold-ms 2000
```
The visible demo calls the same journey implementation as the automated run and keeps the browser open through logout.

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

**Challenge:** Older architecture files and historical report summaries describe earlier SauceDemo or independent-test layouts.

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
