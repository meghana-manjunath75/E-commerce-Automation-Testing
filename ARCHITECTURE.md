# Project Architecture & How Everything Works

## 1. High-Level Overview

This workspace implements a complete **Automated Web & E-Commerce Testing Platform** built with **Python, Selenium WebDriver, Pytest, FastAPI, and Uvicorn**. It supports two complementary workflows under a single unified dashboard (**VerityQA**):

1. **E-Commerce Regression Suite (Page Object Model + Pytest):**
   - Tests 12 real browser scenarios (`TC01`–`TC12`) against `https://www.saucedemo.com/`.
   - Driven 100% by external JSON data (`config/test_data.json`), with zero hardcoded inputs or locators in test files.
   - Supports fast headless execution (`run_tests.py`), slow visible Chrome demonstrations (`run_demo.py`), and live UI execution from the dashboard.

2. **AI-Powered Prompt-Driven Web Testing Agent:**
   - Accepts any target URL, plain-English testing prompt, expected behavior, and JSON test data in the web UI.
   - Converts the prompt into a Pydantic-validated sequence of safe browser actions (`agent/planner.py`) and executes them dynamically in Chrome (`agent/browser_engine.py`), streaming live steps, logs, screenshots, and an HTML report back to the browser via Server-Sent Events (SSE).

---

## 2. System Architecture Diagram

```mermaid
flowchart TB
    User["User / Examiner"] -->|"Opens http://127.0.0.1:8000"| UI["VerityQA Frontend (index.html + app.js)"]
    Launcher["start_project.ps1"] -->|"Starts Port 3000"| DemoApp["Demo Registration App (demo_app/server.py)"]
    Launcher -->|"Starts Port 8000 & Opens Chrome"| API["FastAPI Backend (dashboard/app.py)"]

    UI -->|"POST /api/plan, /api/execute, SSE /stream"| API
    UI -->|"POST /api/run-tests, GET /api/test-runs/{id}"| API

    subgraph AI_Agent["AI Prompt-Driven Agent"]
        API --> Planner["Test Planner (agent/planner.py)"]
        Planner -->|"LLM API (if key set) or Rule-Based Fallback"| Schemas["Pydantic TestPlan (agent/schemas.py)"]
        API --> ExecSvc["Execution Service (agent/execution_service.py)"]
        ExecSvc --> Engine["DynamicBrowserEngine (agent/browser_engine.py)"]
        Engine -->|"Selenium Chrome"| TargetWeb["Target Website (e.g. :3000/register)"]
        ExecSvc --> AgentRep["HTML & JSON Reports (reports/agent_runs/)"]
    end

    subgraph Pytest_POM["E-Commerce Pytest + POM Suite"]
        API --> Runner["TestRunManager (dashboard/services/test_runner.py)"]
        CLI["run_demo.py / run_tests.py"] --> Pytest["Pytest Runner + conftest.py"]
        Runner --> Pytest
        Pytest --> Tests["tests/test_*.py (TC01-TC12)"]
        Tests --> Pages["pages/*.py (POM + WebDriverWait)"]
        Tests --> Config["ConfigReader -> config/test_data.json"]
        Pages -->|"Selenium Chrome"| SauceDemo["https://www.saucedemo.com/"]
        Pytest --> Exporter["HTML, JSON (latest.json) & Excel (.xlsx)"]
    end
```

---

## 3. How Each Layer Works

### A. External Data & Configuration (`config/` & `utils/`)
- **`config/test_data.json`**: Stores `base_url`, browser options (`headless`, `window_width`, `window_height`, `explicit_wait_seconds`), credentials (`valid`, `invalid`, `empty`), product names, sorting labels, checkout form values, and expected headings/error messages.
- **`utils/config_reader.py`**: `ConfigReader.load_test_data()` reads `config/test_data.json` dynamically so tests and fixtures never hardcode input values.

### B. Page Object Model (`pages/`)
- **`pages/base_page.py` (`BasePage`)**: Wraps `WebDriverWait` (with `ignored_exceptions=(StaleElementReferenceException,)`) for `wait_for_visible`, `wait_for_clickable`, `click`, `type_text`, `get_text`, `is_visible`, `get_current_url`, and `get_page_title`.
  - When running a slow demo (`--typing-ms`, `--pause-ms`), `BasePage` types character-by-character and pauses *after* explicit waits succeed—never replacing explicit waits with fixed sleeps.
  - Password fields are masked as `********` in step logs.
- **`pages/login_page.py` (`LoginPage`)**, **`pages/inventory_page.py` (`InventoryPage`)**, **`pages/cart_page.py` (`CartPage`)**, **`pages/checkout_page.py` (`CheckoutPage`)**: Each class encapsulates its own `By.*` / `data-test` locators and high-level page actions (e.g., `login()`, `sort_by_visible_text()`, `add_product_to_cart()`, `open_cart()` which waits for `cart.html`, `fill_customer_information()`).

### C. Pytest Lifecycle, Demo Runners & Multi-Format Reporting
- **`conftest.py`**:
  1. Registers custom CLI flags: `--headed`, `--typing-ms`, `--pause-ms`, `--hold-ms`, and `--demo`.
  2. `driver` fixture creates a fresh Chrome WebDriver session per test (disabling Chrome password manager popups), navigates to `base_url`, records executed steps, optionally holds the browser open (`--hold-ms`) for demo inspection, and always quits in `finally`.
  3. `pytest_runtest_makereport` captures unique timestamped PNG screenshots in `screenshots/` whenever a test fails and embeds them into the HTML report.
  4. `pytest_sessionfinish` exports results to **`test-results/latest.json`** and **`reports/test_cases_results.xlsx`** via `utils/report_exporter.py`.
  5. When invoked by the FastAPI dashboard (`DASHBOARD_RESULTS_FILE`), hooks atomically update per-test live status (`Pending` → `Running` → `Passed`/`Failed`/`Skipped`).
- **`run_demo.py`**: Launches `pytest` with `--headed --demo -s` and configurable `--typing-ms`, `--pause-ms`, `--hold-ms` so every browser interaction and terminal step (`[TC01] ...`) is visible live.
- **`run_tests.py`**: Launches `pytest` in fast headless mode and generates `reports/report.html`, `test-results/latest.json`, and `reports/test_cases_results.xlsx`.

### D. AI-Powered Prompt-Driven Testing Agent (`agent/`)
1. **Validation Schema (`agent/schemas.py`)**:
   - Defines a strict allow-list of `SafeActionType` browser actions (`open_url`, `inspect_page`, `fill_form`, `fill_field`, `select_option`, `click_element`, `submit_form`, `wait_for_transition`, `read_visible_text`, `check_validation_message`, `assert_text_present`, `assert_text_absent`, `assert_url_contains`, `assert_title_contains`, `take_screenshot`).
   - Ensures the LLM never outputs or executes arbitrary Python code.
2. **Test Planner (`agent/planner.py`)**:
   - If `LLM_API_KEY`, `OPENAI_API_KEY`, or `GEMINI_API_KEY` is set in environment variables, calls the configured OpenAI-compatible endpoint (`LLM_BASE_URL`, `LLM_MODEL`) and validates the JSON response with `TestPlan.model_validate(...)`.
   - If no API key is configured, uses a **clearly labeled rule-based fallback** (`planner_mode: "rule_based_fallback"`) supporting duplicate-email registration, empty form validation, invalid login/password validation, search, logout, and checkout validation.
3. **Dynamic Browser Engine (`agent/browser_engine.py`)**:
   - Follows the 7-step Selenium WebDriver workflow:
     1. Create Chrome WebDriver session (`_start_browser`)
     2. Navigate to URL (`open_url`)
     3. Dynamically discover visible `<input>`, `<textarea>`, `<select>`, `<button>`, and `<a>` elements by `label[for]`, `aria-label`, `placeholder`, `name`, `id`, and `type`
     4. Execute actions (`send_keys`, `click`, `Select`, form submit) while masking passwords in logs
     5. Assert expected behavior (`check_validation_message` checks DOM alerts and HTML5 `validationMessage`, rejecting generic 500 server errors)
     6. Record `AssertionResult`, structured logs, and PNG screenshots (`screenshots/agent/<execution_id>/`)
     7. Close the WebDriver session in `finally`
   - Distinguishes verdicts honestly: **`PASS`**, **`FAIL`** (application behaved incorrectly), **`ERROR`** (automation interaction failure), or **`BLOCKED`** (unreachable URL or CAPTCHA detected).
4. **Execution Service & HTML Reports (`agent/execution_service.py`, `agent/report_generator.py`)**:
   - Runs `DynamicBrowserEngine` in a background thread with a concurrency lock (`409 Conflict` if a run is already active).
   - Persists each run to `reports/agent_runs/<execution_id>/result.json`, generates `report.html`, and appends to `reports/agent_history.json`.

### E. FastAPI Backend & VerityQA Frontend (`dashboard/`)
- **`dashboard/app.py` & `dashboard/api/routes.py`**:
  - Serves the VerityQA UI at `/` and static assets at `/static`.
  - **AI Agent Endpoints:** `GET /api/agent/status`, `POST /api/plan`, `POST /api/execute`, `GET /api/execution/{execution_id}`, `GET /api/execution/{execution_id}/stream` (SSE), `GET /api/execution/{execution_id}/logs`, `GET /api/execution/{execution_id}/screenshots`, `GET /api/execution/{execution_id}/report`, `GET /api/history`.
  - **Pytest Suite Endpoints:** `GET /api/project`, `GET /api/test-cases`, `POST /api/run-tests`, `GET /api/test-runs/{run_id}`, `GET /api/test-runs/{run_id}/report`.
- **`dashboard/templates/index.html`, `static/css/styles.css`, `static/js/app.js`**:
  - Provides **Overview**, **Test Runner** (with prompt templates, live SSE step table, dark console logs, screenshot gallery, and HTML report links), **Test Cases** (12 SauceDemo POM cases with status filters), **Execution History**, **Reports**, and **Settings** (Visible Chrome toggle).

### F. Local Demo Target App & Launcher (`demo_app/` & `start_project.ps1`)
- **`demo_app/server.py`**: A lightweight FastAPI web app on `http://127.0.0.1:3000/register` with a Name, Email, Password, and Confirm Password form, in-memory `REGISTERED_EMAILS` tracking, `HTTP 409` duplicate-email validation error rendering, and `POST /reset-demo`.
- **`start_project.ps1`**: Stops any stale listeners on ports `3000` and `8000`, starts `demo_app.server:app` in the background, starts `dashboard.app:app`, polls both HTTP endpoints until `200 OK`, opens `http://127.0.0.1:8000` in Chrome, and cleanly shuts down both processes on `Ctrl+C`.

---

## 4. Security & Reliability Principles
- **No Arbitrary Code Execution:** LLM/planner output is restricted to a Pydantic-validated `SafeActionType` allow-list.
- **No Exposed Secrets:** API keys are read only from server environment variables; test passwords are kept in `config/test_data.json` and masked in logs.
- **No Concurrency Collisions:** Both `AgentExecutionService` and `TestRunManager` use thread locks and return `409 Conflict` if a run is already active.
- **Safe Cleanup:** WebDriver sessions always close in `finally`, and `start_project.ps1` cleans up child server processes on exit.
