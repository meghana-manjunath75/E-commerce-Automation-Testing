"""Pytest fixtures and hooks for Chrome WebDriver management, demo pacing, screenshots, and reporting."""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import time

import pytest
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.options import Options

from utils.config_reader import ConfigReader
from utils.report_exporter import export_excel_workbook, export_latest_json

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


def _get_results_file() -> Path | None:
    path_str = os.environ.get("DASHBOARD_RESULTS_FILE")
    return Path(path_str) if path_str else None


def _get_screenshots_dir() -> Path:
    path_str = os.environ.get("DASHBOARD_SCREENSHOTS_DIR")
    return Path(path_str) if path_str else DEFAULT_SCREENSHOTS_DIR


def _extract_test_id(func_name: str) -> str:
    match = re.search(r"tc(\d+)", func_name, re.IGNORECASE)
    return f"TC{match.group(1).zfill(2)}" if match else func_name


def _build_case_metadata(tc_id: str, data: dict) -> dict:
    """Build preconditions, masked input_data, and expected_result from external JSON."""
    creds = data.get("credentials", {})
    products = data.get("products", {})
    checkout = data.get("checkout", {})
    expected = data.get("expected", {})

    mapping = {
        "TC01": {
            "preconditions": f"Browser opened at {data.get('base_url')}",
            "input_data": {"username": creds.get("valid", {}).get("username", ""), "password": "********"},
            "expected_result": f"Navigate to {expected.get('inventory_url_fragment')} with heading '{expected.get('products_heading')}'.",
        },
        "TC02": {
            "preconditions": f"Browser opened at {data.get('base_url')}",
            "input_data": {"username": creds.get("invalid", {}).get("username", ""), "password": "********"},
            "expected_result": f"Display error containing '{expected.get('login_error_invalid')}'.",
        },
        "TC03": {
            "preconditions": f"Browser opened at {data.get('base_url')}",
            "input_data": {"username": "", "password": ""},
            "expected_result": f"Display error containing '{expected.get('login_error_empty')}'.",
        },
        "TC04": {
            "preconditions": "Valid user logged in.",
            "input_data": {"username": creds.get("valid", {}).get("username", "")},
            "expected_result": f"Products page heading '{expected.get('products_heading')}' and >0 items displayed.",
        },
        "TC05": {
            "preconditions": "User on Products page.",
            "input_data": {"sort_option": products.get("sort_options", {}).get("price_low_to_high", "")},
            "expected_result": "Product prices sorted in ascending order (low to high).",
        },
        "TC06": {
            "preconditions": "User on Products page with empty cart.",
            "input_data": {"product": products.get("primary_product", "")},
            "expected_result": "Shopping cart badge count updates from 0 to 1.",
        },
        "TC07": {
            "preconditions": "User added primary product to cart.",
            "input_data": {"product": products.get("primary_product", "")},
            "expected_result": "Cart becomes empty and badge count resets to 0.",
        },
        "TC08": {
            "preconditions": "Two products added to cart.",
            "input_data": {
                "products": [products.get("primary_product", ""), products.get("secondary_product", "")],
                "expected_qty": products.get("expected_single_quantity", "1"),
            },
            "expected_result": "Both selected products and quantity '1' displayed on Cart page.",
        },
        "TC09": {
            "preconditions": "Product in cart and user on Checkout Step One.",
            "input_data": checkout.get("valid", {}),
            "expected_result": f"Advance to {expected.get('checkout_step_two_url_fragment')} ('{expected.get('checkout_overview_heading')}').",
        },
        "TC10": {
            "preconditions": "Product in cart and user on Checkout Step One.",
            "input_data": checkout.get("missing_first_name", {}),
            "expected_result": f"Display validation error '{expected.get('checkout_error_first_name')}'.",
        },
        "TC11": {
            "preconditions": "Valid checkout details submitted on Step One.",
            "input_data": checkout.get("valid", {}),
            "expected_result": f"Display '{expected.get('order_complete_heading')}' and '{expected.get('order_complete_message')}'.",
        },
        "TC12": {
            "preconditions": "Valid user logged in on Products page.",
            "input_data": {"username": creds.get("valid", {}).get("username", "")},
            "expected_result": f"Return to login page with title '{expected.get('login_page_title')}' and visible Login button.",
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
        "tests": tests_list,
    }
    tmp_path = results_file.with_suffix(".tmp")
    tmp_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    os.replace(tmp_path, results_file)


def pytest_addoption(parser: pytest.Parser) -> None:
    """Register custom CLI options for browser mode and slow visible demo pacing."""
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
        default=0,
        help="Delay in milliseconds between keystrokes during visible demo.",
    )
    parser.addoption(
        "--pause-ms",
        action="store",
        type=int,
        default=0,
        help="Delay in milliseconds after each browser action during visible demo.",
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


@pytest.fixture(scope="function")
def driver(request: pytest.FixtureRequest, test_data: dict):
    """Create a fresh Chrome WebDriver session per test and navigate to base_url."""
    browser_cfg = test_data["browser"]
    use_headless = browser_cfg.get("headless", True) and not request.config.getoption("--headed")

    options = Options()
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

    tc_id = _extract_test_id(request.node.name)
    demo_verbose = bool(request.config.getoption("--demo"))
    hold_ms = int(request.config.getoption("--hold-ms"))

    web_driver = None
    try:
        web_driver = webdriver.Chrome(options=options)
        web_driver._demo_config = {  # type: ignore[attr-defined]
            "typing_ms": int(request.config.getoption("--typing-ms")),
            "pause_ms": int(request.config.getoption("--pause-ms")),
            "hold_ms": hold_ms,
            "verbose": demo_verbose,
            "test_case_id": tc_id,
        }
        web_driver._demo_steps = []  # type: ignore[attr-defined]

        if demo_verbose:
            print(f"\n[{tc_id}] Opening {test_data['base_url']}", flush=True)
        web_driver.get(test_data["base_url"])
        web_driver._demo_steps.append(f"Navigated to {test_data['base_url']}")  # type: ignore[attr-defined]

        yield web_driver
    except WebDriverException as exc:
        pytest.fail(f"Failed to start or navigate Chrome WebDriver: {exc}")
    finally:
        if web_driver is not None:
            if request.node.nodeid in _session_records:
                _session_records[request.node.nodeid]["steps_executed"] = list(
                    getattr(web_driver, "_demo_steps", [])
                )
            if hold_ms > 0:
                time.sleep(hold_ms / 1000.0)
            web_driver.quit()


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Initialize structured test records for JSON/Excel export and dashboard live view."""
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
            "description": doc,
            "status": "Pending",
            "duration": 0.0,
            "error_message": "",
            "screenshot": None,
        }
    _write_dashboard_state()


def pytest_runtest_logstart(nodeid: str, location: tuple[str, int | None, str]) -> None:
    """Mark the active test as Running in live results."""
    if _get_results_file() is None:
        return
    if nodeid in _dashboard_state["tests"]:
        _dashboard_state["tests"][nodeid]["status"] = "Running"
        _write_dashboard_state()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    """Capture screenshots on failure and record structured test outcomes."""
    outcome = yield
    report = outcome.get_result()

    screenshot_path_str = None
    screenshot_filename = None
    if report.when in ("setup", "call") and report.failed:
        web_driver = item.funcargs.get("driver")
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
            if screenshot_filename:
                entry["screenshot"] = screenshot_filename
            _write_dashboard_state()


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    """Export test-results/latest.json and reports/test_cases_results.xlsx."""
    ordered_records = [_session_records[nid] for nid in _session_order if nid in _session_records]
    if ordered_records:
        export_latest_json(ordered_records, LATEST_JSON_PATH)
        export_excel_workbook(ordered_records, EXCEL_REPORT_PATH)

    if _get_results_file() is None:
        return
    _dashboard_state["finished_at"] = datetime.now(timezone.utc).isoformat()
    _dashboard_state["exit_status"] = int(exitstatus)
    _write_dashboard_state()
