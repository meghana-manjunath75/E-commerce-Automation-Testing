"""Pytest fixtures and hooks for Chrome WebDriver management, demo pacing, screenshots, and reporting."""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import time
import threading

import pytest
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from utils.config_reader import ConfigReader
from utils.customer_journey import JOURNEY_STAGES
from utils.report_exporter import (
    export_excel_workbook,
    export_html_report,
    export_latest_json,
)

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_SCREENSHOTS_DIR = PROJECT_ROOT / "screenshots"
LATEST_JSON_PATH = PROJECT_ROOT / "test-results" / "latest.json"
EXCEL_REPORT_PATH = PROJECT_ROOT / "reports" / "test_cases_results.xlsx"

_dashboard_state: dict = {
    "tests": {},
    "order": [],
    "started_at": None,
    "finished_at": None,
    "exit_status": None,
}

_session_records: dict[str, dict] = {}
_session_order: list[str] = []
_journey_stage_records: list[dict] = []
_journey_overall: dict = {}
_active_journey_stage: str | None = None
_journey_started_monotonic: float | None = None


def _get_results_file() -> Path | None:
    path_str = os.environ.get("DASHBOARD_RESULTS_FILE")
    return Path(path_str) if path_str else None


def _get_screenshots_dir() -> Path:
    path_str = os.environ.get("DASHBOARD_SCREENSHOTS_DIR")
    return Path(path_str) if path_str else DEFAULT_SCREENSHOTS_DIR


def _demo_settings(request: pytest.FixtureRequest, test_data: dict) -> dict[str, int]:
    if not request.config.getoption("--demo"):
        return {
            "typing_ms": 0,
            "action_pause_ms": 0,
            "navigation_pause_ms": 0,
            "result_hold_ms": 0,
        }

    defaults = test_data.get("demo_pacing", {})
    options = {
        "typing_ms": "typing-ms",
        "action_pause_ms": "pause-ms",
        "navigation_pause_ms": "page-pause-ms",
        "result_hold_ms": "result-hold-ms",
    }
    configured = {}
    for key, option in options.items():
        value = request.config.getoption(f"--{option}")
        configured[key] = int(defaults.get(key, 0) if value is None else value)
    return configured


def _record_dashboard_action(nodeid: str, action: str) -> None:
    if _get_results_file() is None:
        return
    target_id = _active_journey_stage if _active_journey_stage in _dashboard_state["tests"] else nodeid
    if target_id not in _dashboard_state["tests"]:
        return
    _dashboard_state["tests"][target_id]["current_action"] = action
    _write_dashboard_state()


def _extract_test_id(func_name: str) -> str:
    match = re.search(r"(tc|shop)(\d+)", func_name, re.IGNORECASE)
    if not match:
        return func_name
    prefix = "SHOP" if match.group(1).casefold() == "shop" else "TC"
    return f"{prefix}{match.group(2).zfill(2)}"


def _build_case_metadata(tc_id: str, data: dict) -> dict:
    """Build preconditions, masked input_data, and expected_result from external JSON."""
    creds = data.get("credentials", {})
    products = data.get("products", {})
    checkout = data.get("checkout", {})
    expected = data.get("expected", {})

    mapping = {
        "TC01": {
            "preconditions": f"Browser opened at {data.get('login_url', data.get('base_url'))}",
            "input_data": {"username": creds.get("valid", {}).get("username", ""), "password": "********"},
            "expected_result": f"Sign in and display the '{expected.get('products_heading')}' catalogue.",
        },
        "TC02": {
            "preconditions": f"Browser opened at {data.get('login_url', data.get('base_url'))}",
            "input_data": {"username": creds.get("invalid", {}).get("username", ""), "password": "********"},
            "expected_result": f"Reject credentials with '{expected.get('login_error_invalid')}'.",
        },
        "TC03": {
            "preconditions": "Browser opened at the sign-in page.",
            "input_data": {"username": "", "password": ""},
            "expected_result": f"Reject empty credentials with '{expected.get('login_error_empty')}'.",
        },
        "TC04": {
            "preconditions": "User on Products page.",
            "input_data": {},
            "expected_result": f"Show the '{expected.get('products_heading')}' catalogue.",
        },
        "TC05": {
            "preconditions": "User on Products page.",
            "input_data": {"sort": products.get("sort_options", {}).get("price_low_to_high", "")},
            "expected_result": "The displayed product prices are in ascending order.",
        },
        "TC06": {
            "preconditions": "Authenticated user on Products page with an empty cart.",
            "input_data": {"product": products.get("primary_product", "")},
            "expected_result": "Add the product and update the cart badge to 1.",
        },
        "TC07": {
            "preconditions": "Authenticated user has an empty cart.",
            "input_data": {"product": products.get("primary_product", "")},
            "expected_result": "Remove the product and show the empty-cart state.",
        },
        "TC08": {
            "preconditions": "Authenticated user has an empty cart.",
            "input_data": {
                "products": [products.get("primary_product", ""), products.get("secondary_product", "")]
            },
            "expected_result": "Both selected products appear at their expected quantities.",
        },
        "TC09": {
            "preconditions": "Authenticated user has a product in the cart.",
            "input_data": checkout.get("valid", {}),
            "expected_result": f"Continue to '{expected.get('checkout_overview_heading')}'.",
        },
        "TC10": {
            "preconditions": "Authenticated user has a product in the cart.",
            "input_data": checkout.get("missing_first_name", {}),
            "expected_result": f"Display checkout validation '{expected.get('checkout_error_first_name')}'.",
        },
        "TC11": {
            "preconditions": "Valid checkout details and a product in the cart.",
            "input_data": checkout.get("valid", {}),
            "expected_result": f"Display '{expected.get('order_complete_heading')}' and '{expected.get('order_complete_message')}'.",
        },
        "TC12": {
            "preconditions": "User is signed in.",
            "input_data": {},
            "expected_result": f"Sign out and return to '{expected.get('login_url_fragment')}'.",
        },
        "TC13": {
            "preconditions": "Browser opened at the account registration page.",
            "input_data": {
                "name": data.get("registration", {}).get("name", ""),
                "email": "unique address generated per run",
                "password": "********",
                "confirm_password": "********",
            },
            "expected_result": "Register a unique account, show success, and sign in successfully.",
        },
        "SHOP01": {
            "preconditions": "Browser opened at the storefront homepage after logout.",
            "input_data": {"username": creds.get("valid", {}).get("username", ""), "password": "********"},
            "expected_result": "Browse the homepage and sign in once for the shopping journey.",
        },
        "SHOP02": {
            "preconditions": "Shopping journey is signed in.",
            "input_data": {},
            "expected_result": f"Browse the '{expected.get('products_heading')}' catalogue.",
        },
        "SHOP03": {
            "preconditions": "Shopping journey is signed in and on the catalogue.",
            "input_data": {"query": products.get("search_term", "")},
            "expected_result": "Display matching search results.",
        },
        "SHOP04": {
            "preconditions": "Shopping journey is signed in and on the catalogue.",
            "input_data": {
                "category": products.get("filter_category", ""),
                "maximum_price": products.get("filter_max_price", ""),
                "sort": products.get("sort_options", {}).get("price_low_to_high", ""),
            },
            "expected_result": "Show filtered products in ascending price order.",
        },
        "SHOP05": {
            "preconditions": "Shopping journey is signed in and on the catalogue.",
            "input_data": {"product": products.get("primary_product", "")},
            "expected_result": "Display product details and allow wishlist toggling.",
        },
        "SHOP06": {
            "preconditions": "Shopping journey has an empty cart.",
            "input_data": {"product": products.get("primary_product", "")},
            "expected_result": "Add the first product and update the cart count.",
        },
        "SHOP07": {
            "preconditions": "First product is in the shopping cart.",
            "input_data": {"product": products.get("secondary_product", "")},
            "expected_result": "Display both selected products and their quantities.",
        },
        "SHOP08": {
            "preconditions": "Two products are in the shopping cart.",
            "input_data": {"product": products.get("primary_product", ""), "quantity": 2},
            "expected_result": "Update quantity and calculate cart totals correctly.",
        },
        "SHOP09": {
            "preconditions": "Two products are in the shopping cart.",
            "input_data": {"product": products.get("secondary_product", "")},
            "expected_result": "Remove one product and verify the remaining cart totals.",
        },
        "SHOP10": {
            "preconditions": "A product is in the shopping cart.",
            "input_data": checkout.get("missing_first_name", {}),
            "expected_result": "Show required-field validation during checkout.",
        },
        "SHOP11": {
            "preconditions": "Checkout required-field validation has been demonstrated.",
            "input_data": checkout.get("valid", {}),
            "expected_result": f"Review the order at '{expected.get('checkout_overview_heading')}'.",
        },
        "SHOP12": {
            "preconditions": "Valid checkout information and order review are complete.",
            "input_data": {},
            "expected_result": f"Display '{expected.get('order_complete_heading')}'.",
        },
    }
    return mapping.get(
        tc_id,
        {
            "preconditions": f"Browser opened at {data.get('base_url')}",
            "input_data": {},
            "expected_result": "All assertions pass.",
        },
    )


def _write_dashboard_state() -> None:
    results_file = _get_results_file()
    if results_file is None:
        return
    results_file.parent.mkdir(parents=True, exist_ok=True)
    tests_list = [_dashboard_state["tests"][nid] for nid in _dashboard_state["order"]]
    payload = {
        "started_at": _dashboard_state["started_at"],
        "finished_at": _dashboard_state["finished_at"],
        "exit_status": _dashboard_state["exit_status"],
        "overall_journey": _dashboard_state.get("overall_journey", {}),
        "tests": tests_list,
    }
    tmp_path = results_file.with_name(
        f"{results_file.stem}.{threading.get_ident()}.tmp"
    )
    content = json.dumps(payload, indent=2)
    try:
        tmp_path.write_text(content, encoding="utf-8")
        for attempt in range(20):
            try:
                os.replace(tmp_path, results_file)
                break
            except PermissionError:
                if attempt == 19:
                    raise
                time.sleep(0.05)
    finally:
        if tmp_path.exists():
            try:
                tmp_path.unlink()
            except PermissionError:
                pass


def _journey_preconditions(test_id: str, data: dict) -> str:
    if test_id == "TC01":
        return f"Browser opened at {data.get('base_url')} with a clean session."
    if test_id == "TC02":
        return "A unique account was registered in this browser session; no successful login yet."
    if test_id == "TC12":
        return "The order confirmation was reached using the same authenticated session."
    return "The preceding customer journey stages passed in the same authenticated browser session."


def _apply_journey_result(nodeid: str, result: dict, data: dict) -> None:
    global _journey_stage_records, _journey_overall, _active_journey_stage
    stage_records = []
    for stage in result["stages"]:
        status = stage["status"]
        report_status = status
        record = {
            "test_case_id": stage["test_id"],
            "name": stage["name"],
            "description": stage["description"],
            "preconditions": _journey_preconditions(stage["test_id"], data),
            "input_data": {},
            "steps_executed": stage["steps_executed"],
            "expected_result": stage["expected_result"],
            "actual_result": stage["actual_result"],
            "assertion_result": report_status,
            "duration": stage["duration"],
            "screenshot_location": stage.get("screenshot"),
            "status": report_status,
            "error_message": stage["error_message"],
            "current_action": stage["current_action"],
            "nodeid": f"{nodeid}::{stage['test_id']}",
            "pytest_nodeid": nodeid,
            "test_id": stage["test_id"],
            "module": nodeid.split("::", 1)[0],
        }
        stage_records.append(record)
    _journey_stage_records = stage_records
    _journey_overall = {
        "status": result["status"],
        "failed_stage": result["failed_stage"],
        "failure_reason": result["failure_reason"],
        "duration": result["duration"],
        "started_at": result["started_at"],
        "finished_at": result["finished_at"],
    }

    _dashboard_state["overall_journey"] = _journey_overall
    _dashboard_state["tests"] = {}
    _dashboard_state["order"] = []
    for record in stage_records:
        stage_nodeid = record["nodeid"]
        _dashboard_state["order"].append(stage_nodeid)
        stage_status = record["status"]
        if stage_status == "Passed":
            dashboard_status = "Passed"
        elif stage_status == "Failed":
            dashboard_status = "Failed"
        elif stage_status == "Skipped":
            dashboard_status = "Skipped"
        else:
            dashboard_status = stage_status
        _dashboard_state["tests"][stage_nodeid] = {
            **record,
            "status": dashboard_status,
            "error_message": record["error_message"],
            "screenshot": Path(record["screenshot_location"]).name
            if record["screenshot_location"]
            else None,
        }
    active = next((r for r in stage_records if r["status"] == "RUNNING"), None)
    _active_journey_stage = active["nodeid"] if active else None
    if _get_results_file() is not None:
        _write_dashboard_state()


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register browser, continuous-demo, and presentation-pacing options."""
    parser.addoption(
        "--headed",
        action="store_true",
        default=False,
        help="Run Chrome in visible (non-headless) mode, overriding config/test_data.json.",
    )
    parser.addoption(
        "--typing-ms",
        action="store",
        type=int,
        default=None,
        help="Delay in milliseconds between keystrokes during visible demo.",
    )
    parser.addoption(
        "--pause-ms",
        action="store",
        type=int,
        default=None,
        help="Delay in milliseconds after each browser action during visible demo.",
    )
    parser.addoption(
        "--page-pause-ms",
        action="store",
        type=int,
        default=None,
        help="Additional delay after page navigation during demo mode.",
    )
    parser.addoption(
        "--result-hold-ms",
        action="store",
        type=int,
        default=None,
        help="How long to hold each demo test result on screen.",
    )
    parser.addoption(
        "--hold-ms",
        action="store",
        type=int,
        default=0,
        help="Delay in milliseconds before closing browser after each test.",
    )
    parser.addoption(
        "--demo",
        action="store_true",
        default=False,
        help="Print per-step test case actions in the terminal.",
    )


@pytest.fixture(scope="session")
def test_data() -> dict:
    """Load external test data once per test session."""
    return ConfigReader.load_test_data()


@pytest.fixture(scope="session")
def _chrome_session(request: pytest.FixtureRequest, test_data: dict):
    """Keep one Chrome window open for the full suite and close it at teardown."""
    browser_cfg = test_data["browser"]
    use_headless = browser_cfg.get("headless", True) and not request.config.getoption("--headed")

    options = Options()
    options.page_load_strategy = "none"
    if use_headless:
        options.add_argument("--headless=new")
    options.add_argument(
        f"--window-size={browser_cfg.get('window_width', 1920)},{browser_cfg.get('window_height', 1080)}"
    )
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-notifications")
    options.add_experimental_option(
        "prefs",
        {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
        },
    )

    hold_ms = int(request.config.getoption("--hold-ms"))
    web_driver = None
    try:
        web_driver = webdriver.Chrome(options=options)
    except WebDriverException as exc:
        pytest.fail(f"Failed to start Chrome WebDriver: {exc}")

    try:
        yield web_driver
    finally:
        if web_driver is not None:
            if hold_ms > 0:
                time.sleep(hold_ms / 1000.0)
            web_driver.quit()


@pytest.fixture(scope="function")
def driver(request: pytest.FixtureRequest, test_data: dict, _chrome_session):
    """Reset the shared browser to a clean demo-store login page before each case."""
    tc_id = _extract_test_id(request.node.name)
    demo_verbose = bool(request.config.getoption("--demo"))
    web_driver = _chrome_session
    pacing = _demo_settings(request, test_data)
    web_driver._demo_config = {  # type: ignore[attr-defined]
        **pacing,
        "hold_ms": int(request.config.getoption("--hold-ms")),
        "verbose": demo_verbose,
        "test_case_id": tc_id,
    }
    web_driver._demo_action_callback = lambda action: _record_dashboard_action(
        request.node.nodeid,
        action,
    )
    web_driver._demo_steps = []  # type: ignore[attr-defined]
    start_url = test_data.get("login_url", f"{test_data['base_url'].rstrip('/')}/login")

    try:
        if demo_verbose:
            print(f"\n[{tc_id}] Opening {start_url}", flush=True)
        _record_dashboard_action(request.node.nodeid, "Resetting browser session and opening sign-in.")
        web_driver.delete_all_cookies()
        web_driver.get(start_url)
        WebDriverWait(
            web_driver,
            int(test_data["browser"]["explicit_wait_seconds"]),
        ).until(lambda browser: browser.find_elements(By.ID, "login-button"))
        web_driver._demo_steps.append(f"Navigated to {start_url}")  # type: ignore[attr-defined]
    except WebDriverException as exc:
        pytest.fail(f"Failed to reset or navigate Chrome WebDriver: {exc}")

    try:
        yield web_driver
    finally:
        if request.node.nodeid in _session_records:
            _session_records[request.node.nodeid]["steps_executed"] = list(
                getattr(web_driver, "_demo_steps", [])
            )


@pytest.fixture
def journey_driver(request: pytest.FixtureRequest, test_data: dict, _chrome_session):
    """Open one clean browser session and preserve it for the complete customer journey."""
    web_driver = _chrome_session
    pacing = _demo_settings(request, test_data)
    web_driver._demo_config = {
        **pacing,
        "hold_ms": int(request.config.getoption("--hold-ms")),
        "verbose": bool(request.config.getoption("--demo")),
        "continuous_demo": True,
        "test_case_id": "TC01",
    }
    web_driver._demo_steps = []
    web_driver._demo_action_callback = lambda action: _record_dashboard_action(
        request.node.nodeid,
        action,
    )
    web_driver._journey_report_callback = lambda result: _apply_journey_result(
        request.node.nodeid,
        result,
        test_data,
    )
    try:
        web_driver.delete_all_cookies()
        web_driver.get(test_data["base_url"])
        WebDriverWait(
            web_driver,
            int(test_data["browser"]["explicit_wait_seconds"]),
        ).until(lambda browser: browser.find_elements(By.CSS_SELECTOR, ".hero h1"))
        web_driver._demo_steps.append(f"Opened the storefront once at {test_data['base_url']}.")
    except WebDriverException as exc:
        pytest.fail(f"Failed to open the single customer journey browser: {exc}")

    yield web_driver

    if request.node.nodeid in _session_records:
        _session_records[request.node.nodeid]["steps_executed"] = list(
            getattr(web_driver, "_demo_steps", [])
        )


@pytest.fixture
def authenticated_driver(driver, test_data: dict):
    """Provide an isolated signed-in session for shopping-focused regression cases."""
    from pages.login_page import LoginPage

    login = LoginPage(driver, test_data["browser"]["explicit_wait_seconds"])
    login.login(
        test_data["credentials"]["valid"]["username"],
        test_data["credentials"]["valid"]["password"],
    )
    login.wait.until(
        lambda web_driver: test_data["expected"]["inventory_url_fragment"]
        in web_driver.current_url
    )
    return driver


@pytest.fixture
def demo_driver(request: pytest.FixtureRequest, test_data: dict, _chrome_session):
    """Reuse one headed browser and one authenticated storefront session across demo steps."""
    web_driver = _chrome_session
    demo_verbose = bool(request.config.getoption("--demo"))
    pacing = _demo_settings(request, test_data)
    web_driver._demo_config = {  # type: ignore[attr-defined]
        **pacing,
        "verbose": demo_verbose,
        "continuous_demo": True,
        "test_case_id": _extract_test_id(request.node.name),
    }
    web_driver._demo_action_callback = lambda action: _record_dashboard_action(
        request.node.nodeid,
        action,
    )
    web_driver._demo_steps = []  # type: ignore[attr-defined]
    _record_dashboard_action(request.node.nodeid, f"Starting {request.node.name}.")

    if not getattr(web_driver, "_demo_initialized", False):
        try:
            web_driver.delete_all_cookies()
            web_driver.get(test_data["base_url"])
            web_driver._demo_initialized = True  # type: ignore[attr-defined]
            _record_dashboard_action(request.node.nodeid, "Opened Morrow Market storefront.")
            navigation_pause = pacing["navigation_pause_ms"]
            if navigation_pause:
                time.sleep(navigation_pause / 1000.0)
        except WebDriverException as exc:
            pytest.fail(f"Failed to open the demo storefront in Chrome: {exc}")

    return web_driver


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Initialize structured test records for JSON/Excel export and dashboard live view."""
    global _journey_stage_records, _journey_overall
    journey_items = [
        item
        for item in items
        if item.nodeid.replace("\\", "/").endswith(
            ("test_customer_journey.py::test_tc01_to_tc12_customer_journey",
             "test_journey.py::test_tc01_to_tc12_customer_journey_demo")
        )
    ]
    if journey_items:
        _journey_stage_records = []
        _journey_overall = {
            "status": "Pending",
            "failed_stage": None,
            "failure_reason": None,
            "duration": 0.0,
            "started_at": None,
            "finished_at": None,
        }
        _session_records.clear()
        _session_order.clear()
        item = journey_items[0]
        data = ConfigReader.load_test_data()
        _session_order.append(item.nodeid)
        _session_records[item.nodeid] = {
            "test_case_id": "TC01-TC12",
            "name": item.name,
            "description": item.function.__doc__.strip().splitlines()[0],
            "preconditions": "One browser, one newly registered customer, and one shared authenticated session.",
            "input_data": {},
            "steps_executed": [],
            "expected_result": "All 12 ordered customer journey stages pass.",
            "actual_result": "",
            "assertion_result": "",
            "duration": 0.0,
            "screenshot_location": None,
            "status": "SKIPPED",
        }
        for stage in JOURNEY_STAGES:
            _journey_stage_records.append(
                {
                    "test_case_id": stage["test_id"],
                    "name": stage["name"],
                    "description": stage["description"],
                    "preconditions": _journey_preconditions(stage["test_id"], data),
                    "input_data": {},
                    "steps_executed": [],
                    "expected_result": stage["expected_result"],
                    "actual_result": "",
                    "assertion_result": "PENDING",
                    "duration": 0.0,
                    "screenshot_location": None,
                    "status": "Pending",
                    "error_message": "",
                    "current_action": "",
                    "nodeid": f"{item.nodeid}::{stage['test_id']}",
                    "pytest_nodeid": item.nodeid,
                    "test_id": stage["test_id"],
                    "module": item.nodeid.split("::", 1)[0],
                }
            )
        if _get_results_file() is None:
            return
        _dashboard_state["started_at"] = datetime.now(timezone.utc).isoformat()
        _dashboard_state["finished_at"] = None
        _dashboard_state["exit_status"] = None
        _dashboard_state["overall_journey"] = _journey_overall
        _dashboard_state["order"] = []
        _dashboard_state["tests"] = {}
        for record in _journey_stage_records:
            _dashboard_state["order"].append(record["nodeid"])
            _dashboard_state["tests"][record["nodeid"]] = {
                **record,
                "status": "Pending",
                "screenshot": None,
            }
        _write_dashboard_state()
        return

    if items and not items[0].config.getoption("--demo"):
        items.sort(
            key=lambda item: int(
                re.search(r"tc(\d+)", item.name, re.IGNORECASE).group(1)
            )
        )
    data = ConfigReader.load_test_data()
    _session_records.clear()
    _session_order.clear()

    for item in items:
        doc = (
            item.function.__doc__.strip().splitlines()[0]
            if getattr(item, "function", None) and item.function.__doc__
            else ""
        )
        tc_id = _extract_test_id(item.name)
        meta = _build_case_metadata(tc_id, data)
        _session_order.append(item.nodeid)
        _session_records[item.nodeid] = {
            "test_case_id": tc_id,
            "name": item.name,
            "description": doc,
            "preconditions": meta["preconditions"],
            "input_data": meta["input_data"],
            "steps_executed": [],
            "expected_result": meta["expected_result"],
            "actual_result": "",
            "assertion_result": "",
            "duration": 0.0,
            "screenshot_location": None,
            "status": "SKIPPED",
        }

    if _get_results_file() is None:
        return
    _dashboard_state["started_at"] = datetime.now(timezone.utc).isoformat()
    _dashboard_state["finished_at"] = None
    _dashboard_state["exit_status"] = None
    _dashboard_state["order"] = []
    _dashboard_state["tests"] = {}

    for item in items:
        doc = _session_records[item.nodeid]["description"]
        _dashboard_state["order"].append(item.nodeid)
        _dashboard_state["tests"][item.nodeid] = {
            "nodeid": item.nodeid,
            "test_id": _extract_test_id(item.name),
            "name": item.name,
            "module": item.nodeid.split("::", 1)[0],
            "description": doc,
            "status": "Pending",
            "duration": 0.0,
            "current_action": "",
            "error_message": "",
            "expected_result": _session_records[item.nodeid]["expected_result"],
            "actual_result": "",
            "screenshot": None,
        }
    _write_dashboard_state()


def pytest_runtest_logstart(nodeid: str, location: tuple[str, int | None, str]) -> None:
    """Mark the active test as Running in live results."""
    global _journey_started_monotonic
    if "::test_tc01_to_tc12_customer_journey" in nodeid:
        _journey_started_monotonic = time.monotonic()
        _journey_overall["started_at"] = datetime.now(timezone.utc).isoformat()
    if _get_results_file() is None:
        return
    journey_first = f"{nodeid}::TC01"
    if journey_first in _dashboard_state["tests"]:
        _dashboard_state["tests"][journey_first]["status"] = "Running"
        _dashboard_state["tests"][journey_first]["current_action"] = "Starting the customer journey."
        _journey_overall["status"] = "Running"
        _dashboard_state["overall_journey"] = _journey_overall
        _write_dashboard_state()
        return
    if nodeid in _dashboard_state["tests"]:
        _dashboard_state["tests"][nodeid]["status"] = "Running"
        _dashboard_state["tests"][nodeid]["current_action"] = "Starting test setup."
        _write_dashboard_state()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """Capture screenshots on failure and record structured test outcomes."""
    outcome = yield
    report = outcome.get_result()

    if "::test_tc01_to_tc12_customer_journey" in item.nodeid and report.when == "teardown":
        _journey_overall["finished_at"] = datetime.now(timezone.utc).isoformat()
        if _journey_started_monotonic is not None:
            _journey_overall["duration"] = round(
                time.monotonic() - _journey_started_monotonic,
                3,
            )

    screenshot_path_str = None
    screenshot_filename = None
    if report.when in ("setup", "call") and report.failed:
        web_driver = (
            item.funcargs.get("journey_driver")
            or item.funcargs.get("driver")
            or item.funcargs.get("demo_driver")
        )
        if web_driver is not None:
            screenshots_dir = _get_screenshots_dir()
            screenshots_dir.mkdir(parents=True, exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            safe_name = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in item.name)
            screenshot_path = screenshots_dir / f"FAIL_{safe_name}_{timestamp}.png"
            try:
                web_driver.save_screenshot(str(screenshot_path))
                screenshot_filename = screenshot_path.name
                screenshot_path_str = str(screenshot_path.relative_to(PROJECT_ROOT))
                pytest_html = item.config.pluginmanager.getplugin("html")
                if pytest_html is not None:
                    extras = getattr(report, "extras", [])
                    extras.append(pytest_html.extras.image(str(screenshot_path)))
                    report.extras = extras
            except WebDriverException:
                pass

    if item.nodeid in _session_records and report.when == "call":
        if report.passed:
            _session_records[item.nodeid]["status"] = "PASS"
            _session_records[item.nodeid]["actual_result"] = "All 12 journey stages passed."
            _session_records[item.nodeid]["assertion_result"] = "PASS"
        elif report.failed:
            _session_records[item.nodeid]["status"] = "FAIL"
            _session_records[item.nodeid]["actual_result"] = (
                report.longreprtext.splitlines()[-1] if report.longreprtext else "Journey failed."
            )
            _session_records[item.nodeid]["assertion_result"] = "FAIL"
            _journey_overall["status"] = "Failed"
            if not _journey_overall.get("failure_reason"):
                _journey_overall["failure_reason"] = _session_records[item.nodeid]["actual_result"]
        if screenshot_path_str:
            _session_records[item.nodeid]["screenshot_location"] = screenshot_path_str
            failed_stage = _journey_overall.get("failed_stage")
            stage = next(
                (record for record in _journey_stage_records if record["test_case_id"] == failed_stage),
                None,
            )
            if stage is not None:
                stage["screenshot_location"] = screenshot_path_str
                stage["screenshot"] = screenshot_filename
                dashboard_entry = _dashboard_state["tests"].get(stage["nodeid"])
                if dashboard_entry is not None:
                    dashboard_entry["screenshot"] = screenshot_filename
                    dashboard_entry["screenshot_location"] = screenshot_path_str
                    _write_dashboard_state()

    if item.nodeid in _session_records:
        rec = _session_records[item.nodeid]
        if report.when == "call" or (report.when in ("setup", "teardown") and (report.failed or report.skipped)):
            rec["duration"] = round(float(rec["duration"]) + float(report.duration), 3)
            if report.passed:
                rec["status"] = "PASS"
                rec["actual_result"] = rec["expected_result"]
                rec["assertion_result"] = "PASS - All Selenium assertions succeeded"
            elif report.failed:
                rec["status"] = "FAIL" if report.when == "call" else "ERROR"
                rec["actual_result"] = report.longreprtext.splitlines()[-1] if report.longreprtext else "Test failed"
                rec["assertion_result"] = f"{rec['status']} - {rec['actual_result']}"
            elif report.skipped:
                rec["status"] = "SKIPPED"
                rec["actual_result"] = str(report.longrepr)
                rec["assertion_result"] = "SKIPPED"
            if report.passed:
                test_driver = (
                    item.funcargs.get("journey_driver")
                    or item.funcargs.get("driver")
                    or item.funcargs.get("demo_driver")
                )
                if test_driver is not None:
                    rec["actual_result"] = (
                        "All Selenium assertions passed. "
                        f"Browser: {test_driver.current_url} "
                        f"(title: {test_driver.title})."
                    )
                else:
                    rec["actual_result"] = "All Selenium assertions passed."
            if screenshot_path_str:
                rec["screenshot_location"] = screenshot_path_str

            if item.config.getoption("--demo"):
                print(f"  [{rec['test_case_id']}] Result: {rec['status']} ({rec['duration']}s)", flush=True)

    if _get_results_file() is not None and item.nodeid in _dashboard_state["tests"]:
        entry = _dashboard_state["tests"][item.nodeid]
        if report.when == "call" or (report.when in ("setup", "teardown") and (report.failed or report.skipped)):
            if report.passed:
                entry["status"] = "Passed"
            elif report.failed:
                entry["status"] = "Failed"
                entry["error_message"] = report.longreprtext
            elif report.skipped:
                entry["status"] = "Skipped"
                entry["error_message"] = str(report.longrepr)
            entry["duration"] = round(float(entry["duration"]) + float(report.duration), 3)
            session_record = _session_records.get(item.nodeid, {})
            entry["expected_result"] = session_record.get("expected_result", "")
            entry["actual_result"] = session_record.get("actual_result", "")
            entry["current_action"] = (
                "Test step passed."
                if report.passed
                else "Test step skipped."
                if report.skipped
                else "Test step failed."
            )
            if screenshot_filename:
                entry["screenshot"] = screenshot_filename
            _write_dashboard_state()

    if report.when == "call" and item.config.getoption("--demo"):
        test_driver = item.funcargs.get("driver") or item.funcargs.get("demo_driver")
        demo_config = getattr(test_driver, "_demo_config", {})
        result_hold_ms = int(demo_config.get("result_hold_ms", 0))
        if result_hold_ms:
            time.sleep(result_hold_ms / 1000.0)


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    """Export test-results/latest.json and reports/test_cases_results.xlsx."""
    if session.config.option.collectonly:
        return
    if _journey_stage_records:
        for record in _journey_stage_records:
            if record["status"] in {"Pending", "Running"}:
                record["status"] = "Skipped"
                record["assertion_result"] = "SKIPPED"
                record["actual_result"] = "Not executed because the journey did not reach this stage."
        if _journey_overall.get("status") in {"Pending", "Running"}:
            _journey_overall["status"] = "Error" if exitstatus else "Failed"
            _journey_overall["failure_reason"] = (
                "The journey ended before all stages reported a result."
            )
        if not _journey_overall.get("finished_at"):
            _journey_overall["finished_at"] = datetime.now(timezone.utc).isoformat()
        if not _journey_overall.get("duration"):
            _journey_overall["duration"] = round(
                sum(float(record.get("duration", 0.0)) for record in _journey_stage_records),
                3,
            )
        ordered_records = _journey_stage_records
    else:
        ordered_records = [_session_records[nid] for nid in _session_order if nid in _session_records]
    if ordered_records:
        export_latest_json(
            ordered_records,
            LATEST_JSON_PATH,
            overall_journey=_journey_overall if _journey_stage_records else None,
        )
        export_excel_workbook(ordered_records, EXCEL_REPORT_PATH)
        if _journey_stage_records:
            export_html_report(
                ordered_records,
                PROJECT_ROOT / "reports" / "customer_journey_report.html",
                _journey_overall,
            )

    if _get_results_file() is not None and _journey_stage_records:
        _dashboard_state["overall_journey"] = _journey_overall
        _dashboard_state["tests"] = {
            record["nodeid"]: {
                **record,
                "status": {
                    "PASS": "Passed",
                    "FAIL": "Failed",
                    "SKIPPED": "Skipped",
                    "PENDING": "Skipped",
                    "RUNNING": "Running",
                    "Passed": "Passed",
                    "Failed": "Failed",
                    "Skipped": "Skipped",
                    "Pending": "Skipped",
                    "Running": "Running",
                }.get(record["status"], record["status"]),
                "screenshot": Path(record["screenshot_location"]).name
                if record.get("screenshot_location")
                else None,
            }
            for record in _journey_stage_records
        }
        _dashboard_state["order"] = [record["nodeid"] for record in _journey_stage_records]

    if _get_results_file() is None:
        return
    _dashboard_state["finished_at"] = datetime.now(timezone.utc).isoformat()
    _dashboard_state["exit_status"] = int(exitstatus)
    _write_dashboard_state()
