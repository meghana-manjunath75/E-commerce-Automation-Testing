"""Dynamic Selenium WebDriver execution engine for AI-generated test plans."""

from datetime import datetime, timezone
import json
from pathlib import Path
import time
from typing import Callable

from selenium import webdriver
from selenium.common.exceptions import (
    ElementNotInteractableException,
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from agent.schemas import (
    AssertionResult,
    BrowserAction,
    LogEntry,
    StepExecutionRecord,
    TestPlan,
)


class DynamicBrowserEngine:
    """Executes restricted, validated BrowserActions against a real Chrome browser."""

    def __init__(
        self,
        execution_id: str,
        screenshots_dir: Path,
        headed: bool = False,
        timeout_seconds: int = 10,
        on_update: Callable[[], None] | None = None,
    ) -> None:
        self.execution_id = execution_id
        self.screenshots_dir = screenshots_dir
        self.screenshots_dir.mkdir(parents=True, exist_ok=True)
        self.headed = headed
        self.timeout_seconds = timeout_seconds
        self.on_update = on_update

        self.driver: webdriver.Chrome | None = None
        self.logs: list[LogEntry] = []
        self.steps: list[StepExecutionRecord] = []
        self.assertions: list[AssertionResult] = []
        self.screenshots: list[dict] = []
        self.observed_elements: list[dict] = []
        self.actual_observations: list[str] = []

    def _log(self, level: str, message: str, step_number: int | None = None) -> None:
        self.logs.append(
            LogEntry(
                timestamp=datetime.now(timezone.utc).isoformat(),
                level=level,  # type: ignore[arg-type]
                step_number=step_number,
                message=message,
            )
        )
        if self.on_update:
            self.on_update()

    def _start_browser(self) -> None:
        options = Options()
        if not self.headed:
            options.add_argument("--headless=new")
        options.add_argument("--window-size=1440,900")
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
        self.driver = webdriver.Chrome(options=options)
        self.driver.set_page_load_timeout(20)

    def _take_screenshot(self, label: str, step_number: int | None = None) -> str | None:
        if not self.driver:
            return None
        safe_label = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in label)
        ts = datetime.now().strftime("%H%M%S_%f")
        filename = f"{safe_label}_{ts}.png"
        path = self.screenshots_dir / filename
        try:
            self.driver.save_screenshot(str(path))
            self.screenshots.append(
                {
                    "filename": filename,
                    "label": label,
                    "step_number": step_number,
                    "url": f"/api/execution/{self.execution_id}/screenshots/{filename}",
                }
            )
            if self.on_update:
                self.on_update()
            return filename
        except WebDriverException:
            return None

    def _check_for_captcha_or_block(self) -> str | None:
        if not self.driver:
            return None
        src = self.driver.page_source.lower()
        for marker in ("g-recaptcha", "hcaptcha", "cf-turnstile", "verify you are human"):
            if marker in src:
                return f"Anti-bot / CAPTCHA gate detected ({marker}). Stopping execution."
        return None

    def _discover_inputs(self) -> list[dict]:
        assert self.driver is not None
        labels_by_for: dict[str, str] = {}
        for lbl in self.driver.find_elements(By.TAG_NAME, "label"):
            for_attr = lbl.get_attribute("for")
            if for_attr and lbl.text.strip():
                labels_by_for[for_attr] = lbl.text.strip()

        discovered = []
        for el in self.driver.find_elements(By.CSS_SELECTOR, "input, textarea, select"):
            try:
                if not el.is_displayed():
                    continue
                el_type = (el.get_attribute("type") or el.tag_name).lower()
                if el_type in ("hidden", "submit", "button", "reset"):
                    continue
                el_id = el.get_attribute("id") or ""
                el_name = el.get_attribute("name") or ""
                placeholder = el.get_attribute("placeholder") or ""
                aria_label = el.get_attribute("aria-label") or ""
                label_text = labels_by_for.get(el_id, "")
                discovered.append(
                    {
                        "element": el,
                        "tag": el.tag_name.lower(),
                        "type": el_type,
                        "id": el_id,
                        "name": el_name,
                        "placeholder": placeholder,
                        "aria_label": aria_label,
                        "label": label_text,
                    }
                )
            except StaleElementReferenceException:
                continue
        return discovered

    def _score_field_match(self, field_info: dict, key: str) -> int:
        norm_key = key.lower().replace("_", " ").strip()
        compact_key = key.lower().replace("_", "").replace("-", "").strip()
        candidates = [
            field_info["name"],
            field_info["id"],
            field_info["label"],
            field_info["aria_label"],
            field_info["placeholder"],
            field_info["type"],
        ]
        best = 0
        for raw in candidates:
            val = raw.lower().strip()
            if not val:
                continue
            compact_val = val.replace("_", "").replace("-", "").replace(" ", "")
            if val == norm_key or compact_val == compact_key:
                best = max(best, 100)
            elif norm_key in val or compact_key in compact_val:
                best = max(best, 70)
        return best

    def _find_best_input(self, key: str, inputs: list[dict]) -> WebElement | None:
        scored = [(self._score_field_match(item, key), item["element"]) for item in inputs]
        scored = [(score, el) for score, el in scored if score > 0]
        if not scored:
            return None
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return scored[0][1]

    def _fill_single_element(self, el: WebElement, field_key: str, value: str) -> None:
        tag = el.tag_name.lower()
        el_type = (el.get_attribute("type") or "").lower()
        masked = "********" if ("password" in field_key.lower() or el_type == "password") else value
        if tag == "select":
            Select(el).select_by_visible_text(value)
        else:
            el.clear()
            if value:
                el.send_keys(value)
        self._log("INFO", f"Filled field '{field_key}' with '{masked}'")

    def _find_clickable(self, target: str) -> WebElement | None:
        assert self.driver is not None
        norm_target = target.lower().strip()
        candidates = self.driver.find_elements(
            By.CSS_SELECTOR,
            "button, input[type='submit'], input[type='button'], a, [role='button']",
        )
        exact_matches: list[WebElement] = []
        partial_matches: list[WebElement] = []
        for el in candidates:
            try:
                if not el.is_displayed():
                    continue
                text = (el.text or el.get_attribute("value") or el.get_attribute("aria-label") or "").strip().lower()
                if not text:
                    continue
                if text == norm_target:
                    exact_matches.append(el)
                elif norm_target in text:
                    partial_matches.append(el)
            except StaleElementReferenceException:
                continue

        if len(exact_matches) == 1:
            return exact_matches[0]
        if len(exact_matches) > 1:
            raise ValueError(f"Ambiguous clickable element: {len(exact_matches)} exact matches for '{target}'.")
        if len(partial_matches) == 1:
            return partial_matches[0]
        if len(partial_matches) > 1:
            raise ValueError(f"Ambiguous clickable element: {len(partial_matches)} partial matches for '{target}'.")
        return None

    def _collect_validation_messages(self) -> list[str]:
        assert self.driver is not None
        messages: list[str] = []
        selectors = [
            "[role='alert']",
            ".error",
            ".error-message",
            ".alert-danger",
            ".alert-error",
            ".invalid-feedback",
            "[data-test='error']",
            "#error",
            ".validation-error",
        ]
        for sel in selectors:
            for el in self.driver.find_elements(By.CSS_SELECTOR, sel):
                try:
                    if el.is_displayed() and el.text.strip():
                        txt = el.text.strip()
                        if txt not in messages:
                            messages.append(txt)
                except StaleElementReferenceException:
                    continue

        # Also check HTML5 constraint validation messages on visible inputs
        for el in self.driver.find_elements(By.CSS_SELECTOR, "input, textarea, select"):
            try:
                if el.is_displayed():
                    val_msg = el.get_attribute("validationMessage") or ""
                    if val_msg.strip() and val_msg.strip() not in messages:
                        messages.append(val_msg.strip())
            except StaleElementReferenceException:
                continue
        return messages

    def execute_plan(self, plan: TestPlan) -> dict:
        """Run the validated TestPlan in Chrome and return the complete result dictionary."""
        start_time = time.monotonic()
        self.steps = [
            StepExecutionRecord(
                step_number=a.step_number,
                action=a.action,
                description=a.description,
                status="Pending",
            )
            for a in plan.browser_actions
        ]

        verdict = "PASS"
        error_reason = ""
        blocked_reason = ""

        self._log("INFO", f"Starting browser session (headed={self.headed})")
        try:
            self._start_browser()
            self._log("SUCCESS", "Chrome WebDriver launched successfully")
        except WebDriverException as exc:
            self._log("ERROR", f"Failed to launch Chrome WebDriver: {exc}")
            return self._build_result(plan, "ERROR", start_time, f"Browser startup error: {exc}")

        try:
            for idx, action in enumerate(plan.browser_actions):
                step_rec = self.steps[idx]
                step_rec.status = "Running"
                step_start = time.monotonic()
                self._log("INFO", f"Step {action.step_number}: {action.description}", action.step_number)

                try:
                    step_detail = self._run_action(action, plan)
                    step_rec.status = "Passed"
                    step_rec.details = step_detail
                    step_rec.duration = round(time.monotonic() - step_start, 3)
                    self._log("SUCCESS", f"Step {action.step_number} passed: {step_detail}", action.step_number)

                    captcha_msg = self._check_for_captcha_or_block()
                    if captcha_msg:
                        blocked_reason = captcha_msg
                        verdict = "BLOCKED"
                        self._log("WARNING", captcha_msg, action.step_number)
                        break

                except AssertionError as exc:
                    step_rec.status = "Failed"
                    step_rec.details = str(exc)
                    step_rec.duration = round(time.monotonic() - step_start, 3)
                    verdict = "FAIL"
                    self._log("ERROR", f"Assertion failed at Step {action.step_number}: {exc}", action.step_number)
                    self._take_screenshot(f"step_{action.step_number}_fail", action.step_number)
                except (TimeoutException, NoSuchElementException, ElementNotInteractableException, ValueError, WebDriverException) as exc:
                    step_rec.status = "Error"
                    step_rec.details = str(exc)
                    step_rec.duration = round(time.monotonic() - step_start, 3)
                    if "ERR_CONNECTION_REFUSED" in str(exc) or "ERR_NAME_NOT_RESOLVED" in str(exc):
                        verdict = "BLOCKED"
                        blocked_reason = f"Target URL unreachable: {exc}"
                    else:
                        verdict = "ERROR"
                        error_reason = str(exc)
                    self._log("ERROR", f"Execution error at Step {action.step_number}: {exc}", action.step_number)
                    self._take_screenshot(f"step_{action.step_number}_error", action.step_number)
                    break
        finally:
            if self.driver is not None:
                self.driver.quit()
                self._log("INFO", "Browser session closed")

        if any(not a.passed for a in self.assertions) and verdict == "PASS":
            verdict = "FAIL"

        return self._build_result(
            plan,
            verdict,
            start_time,
            blocked_reason or error_reason,
        )

    def _run_action(self, action: BrowserAction, plan: TestPlan) -> str:
        assert self.driver is not None
        wait = WebDriverWait(self.driver, self.timeout_seconds)

        if action.action == "open_url":
            url = action.target or plan.target_url
            self.driver.get(url)
            wait.until(lambda d: d.execute_script("return document.readyState") == "complete")
            msg = f"Opened {self.driver.current_url} (Title: '{self.driver.title}')"
            self.actual_observations.append(msg)
            return msg

        if action.action == "inspect_page":
            inputs = self._discover_inputs()
            summary = [
                {
                    "tag": i["tag"],
                    "type": i["type"],
                    "name": i["name"],
                    "id": i["id"],
                    "label": i["label"] or i["placeholder"] or i["aria_label"],
                }
                for i in inputs
            ]
            self.observed_elements = summary
            msg = f"Discovered {len(summary)} visible form fields: {[s['name'] or s['id'] or s['label'] for s in summary]}"
            self.actual_observations.append(msg)
            return msg

        if action.action == "fill_form":
            data_dict = plan.test_data
            if action.value:
                try:
                    data_dict = json.loads(action.value)
                except json.JSONDecodeError:
                    pass
            inputs = self._discover_inputs()
            if not inputs:
                raise NoSuchElementException("No visible input fields found on the page.")
            filled = []
            for key, val in data_dict.items():
                el = self._find_best_input(key, inputs)
                if el is not None:
                    self._fill_single_element(el, key, str(val))
                    filled.append(key)
            if not filled and data_dict:
                raise NoSuchElementException(f"Could not match any test_data fields {list(data_dict.keys())} to visible inputs.")
            return f"Populated fields: {filled}"

        if action.action == "fill_field":
            inputs = self._discover_inputs()
            el = self._find_best_input(action.target, inputs)
            if el is None:
                raise NoSuchElementException(f"Input field '{action.target}' not found.")
            value = action.value
            if value.startswith("{{") and value.endswith("}}"):
                key = value[2:-2].strip()
                value = str(plan.test_data.get(key, ""))
            self._fill_single_element(el, action.target, value)
            return f"Populated '{action.target}'"

        if action.action == "select_option":
            inputs = self._discover_inputs()
            el = self._find_best_input(action.target, inputs)
            if el is None:
                raise NoSuchElementException(f"Dropdown '{action.target}' not found.")
            Select(el).select_by_visible_text(action.value)
            return f"Selected '{action.value}' in '{action.target}'"

        if action.action == "click_element":
            el = self._find_clickable(action.target)
            if el is None:
                raise NoSuchElementException(f"Clickable element '{action.target}' not found.")
            wait.until(EC.element_to_be_clickable(el))
            el.click()
            return f"Clicked '{action.target}'"

        if action.action == "submit_form":
            el = self._find_clickable(action.target) if action.target else None
            if el is not None:
                el.click()
                return f"Submitted form via '{action.target}'"
            submit_btns = [
                b
                for b in self.driver.find_elements(By.CSS_SELECTOR, "button[type='submit'], input[type='submit']")
                if b.is_displayed()
            ]
            if len(submit_btns) == 1:
                submit_btns[0].click()
                return "Submitted form via visible submit button"
            if len(submit_btns) > 1:
                raise ValueError(f"Ambiguous submit controls: found {len(submit_btns)} visible submit buttons.")
            raise NoSuchElementException("No visible submit button found on the page.")

        if action.action == "wait_for_transition":
            seconds = float(action.value) if action.value.replace(".", "", 1).isdigit() else 1.5
            time.sleep(min(seconds, 5.0))
            wait.until(lambda d: d.execute_script("return document.readyState") == "complete")
            return f"Waited for transition; current URL is {self.driver.current_url}"

        if action.action == "read_visible_text":
            body_text = self.driver.find_element(By.TAG_NAME, "body").text.strip()
            snippet = " ".join(body_text.split())[:300]
            self.actual_observations.append(f"Visible page text: {snippet}")
            return f"Read page text ({len(body_text)} chars)"

        if action.action == "check_validation_message":
            body_text = self.driver.find_element(By.TAG_NAME, "body").text.strip()
            lower_body = body_text.lower()
            if "internal server error" in lower_body or "500 error" in lower_body:
                self.assertions.append(
                    AssertionResult(
                        rule="Meaningful validation message (not generic 500 server error)",
                        passed=False,
                        evidence=f"Observed generic server error instead of validation: {body_text[:200]}",
                    )
                )
                raise AssertionError("Application returned a generic server error instead of a validation message.")

            messages = self._collect_validation_messages()
            keywords = [k.strip().lower() for k in action.target.split(",") if k.strip()]
            combined = " | ".join(messages) if messages else body_text[:300]
            matched = any(kw in combined.lower() for kw in keywords) if keywords else bool(messages)

            self.assertions.append(
                AssertionResult(
                    rule=f"Validation message contains one of {keywords}",
                    passed=matched,
                    evidence=f"Observed validation/text: '{combined}'",
                )
            )
            self.actual_observations.append(f"Validation check -> '{combined}'")
            if not matched:
                raise AssertionError(f"Expected validation keywords {keywords}, but observed: '{combined}'")
            return f"Validated error message: '{combined}'"

        if action.action == "assert_text_present":
            body_text = self.driver.find_element(By.TAG_NAME, "body").text
            passed = action.value.lower() in body_text.lower()
            self.assertions.append(
                AssertionResult(
                    rule=f"Text present: '{action.value}'",
                    passed=passed,
                    evidence=f"Found={passed} on {self.driver.current_url}",
                )
            )
            if not passed:
                raise AssertionError(f"Expected text '{action.value}' was not found on page.")
            return f"Verified text present: '{action.value}'"

        if action.action == "assert_text_absent":
            body_text = self.driver.find_element(By.TAG_NAME, "body").text
            passed = action.value.lower() not in body_text.lower()
            self.assertions.append(
                AssertionResult(
                    rule=f"Text absent: '{action.value}'",
                    passed=passed,
                    evidence=f"Absent={passed} on {self.driver.current_url}",
                )
            )
            if not passed:
                raise AssertionError(f"Unexpected text '{action.value}' was found on page.")
            return f"Verified text absent: '{action.value}'"

        if action.action == "assert_url_contains":
            current = self.driver.current_url
            passed = action.value.lower() in current.lower()
            self.assertions.append(
                AssertionResult(
                    rule=f"URL contains '{action.value}'",
                    passed=passed,
                    evidence=f"Current URL: {current}",
                )
            )
            if not passed:
                raise AssertionError(f"Expected URL to contain '{action.value}', got '{current}'.")
            return f"Verified URL contains '{action.value}'"

        if action.action == "assert_title_contains":
            title = self.driver.title
            passed = action.value.lower() in title.lower()
            self.assertions.append(
                AssertionResult(
                    rule=f"Title contains '{action.value}'",
                    passed=passed,
                    evidence=f"Current title: '{title}'",
                )
            )
            if not passed:
                raise AssertionError(f"Expected title to contain '{action.value}', got '{title}'.")
            return f"Verified title contains '{action.value}'"

        if action.action == "take_screenshot":
            fname = self._take_screenshot(action.target or f"step_{action.step_number}", action.step_number)
            return f"Captured screenshot: {fname}" if fname else "Screenshot failed"

        raise ValueError(f"Unsupported action: {action.action}")

    def _build_result(
        self,
        plan: TestPlan,
        verdict: str,
        start_time: float,
        extra_reason: str = "",
    ) -> dict:
        duration = round(time.monotonic() - start_time, 2)
        actual_summary = "; ".join(self.actual_observations) if self.actual_observations else extra_reason
        if extra_reason and extra_reason not in actual_summary:
            actual_summary = f"{actual_summary} | {extra_reason}".strip(" |")

        return {
            "verdict": verdict,
            "duration": duration,
            "actual_result": actual_summary or "Execution finished.",
            "assertion_results": [a.model_dump() for a in self.assertions],
            "execution_steps": [s.model_dump() for s in self.steps],
            "observed_elements": self.observed_elements,
            "screenshots": self.screenshots,
            "logs": [l.model_dump() for l in self.logs],
        }
