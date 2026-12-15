"""Background pytest execution service with concurrency lock and history persistence."""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
import time
import uuid

from dashboard.services.test_discovery import discover_test_cases
from utils.report_exporter import export_html_report

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
REPORTS_DIR = PROJECT_ROOT / "reports"
RUNS_REPORTS_DIR = REPORTS_DIR / "runs"
SCREENSHOTS_RUNS_DIR = PROJECT_ROOT / "screenshots" / "runs"
HISTORY_FILE = REPORTS_DIR / "history.json"


class TestRunManager:
    """Manages real pytest subprocess execution, live status polling, and run history."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._active_run_id: str | None = None
        self._active_process: subprocess.Popen | None = None
        self._runs: dict[str, dict] = {}

    def is_running(self) -> bool:
        with self._lock:
            return self._active_run_id is not None

    def get_active_run_id(self) -> str | None:
        with self._lock:
            return self._active_run_id

    def start_run(
        self,
        headed: bool = True,
        nodeid: str | None = None,
        demo_mode: bool = False,
    ) -> tuple[bool, str, str | None]:
        """Start the predefined pytest suite in a background thread.

        Returns:
            (started, message, run_id)
        """
        with self._lock:
            if self._active_run_id is not None:
                return False, f"A test run ({self._active_run_id}) is already in progress.", self._active_run_id
            if nodeid:
                return False, "The customer journey is atomic; individual stages cannot run separately.", None

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            run_id = f"run_{timestamp}_{uuid.uuid4().hex[:6]}"
            run_report_dir = RUNS_REPORTS_DIR / run_id
            run_screenshots_dir = SCREENSHOTS_RUNS_DIR / run_id
            run_report_dir.mkdir(parents=True, exist_ok=True)
            run_screenshots_dir.mkdir(parents=True, exist_ok=True)

            discovered = discover_test_cases(demo_mode=demo_mode)
            initial_tests = [
                {
                    "nodeid": tc["nodeid"],
                    "pytest_nodeid": tc["pytest_nodeid"],
                    "test_id": tc["test_id"],
                    "name": tc["name"],
                    "module": tc["module"],
                    "description": tc["description"],
                    "expected_result": tc["expected_result"],
                    "status": "Pending",
                    "duration": 0.0,
                    "current_action": "",
                    "error_message": "",
                    "screenshot": None,
                }
                for tc in discovered
            ]

            self._runs[run_id] = {
                "run_id": run_id,
                "status": "Running",
                "demo_mode": demo_mode,
                "started_at": datetime.now(timezone.utc).isoformat(),
                "finished_at": None,
                "duration": 0.0,
                "report_path": str(run_report_dir / "report.html"),
                "results_file": str(run_report_dir / "results.json"),
                "screenshots_dir": str(run_screenshots_dir),
                "tests": initial_tests,
                "error": None,
            }
            self._active_run_id = run_id

        thread = threading.Thread(
            target=self._execute_pytest,
            args=(run_id, headed or demo_mode, nodeid, demo_mode),
            daemon=True,
        )
        thread.start()
        return True, "Test execution started.", run_id

    def _execute_pytest(
        self,
        run_id: str,
        headed: bool,
        nodeid: str | None = None,
        demo_mode: bool = False,
    ) -> None:
        run_info = self._runs[run_id]
        results_file = Path(run_info["results_file"])
        report_file = Path(run_info["report_path"])
        screenshots_dir = Path(run_info["screenshots_dir"])

        env = os.environ.copy()
        env["DASHBOARD_RESULTS_FILE"] = str(results_file)
        env["DASHBOARD_SCREENSHOTS_DIR"] = str(screenshots_dir)

        cmd = [
            sys.executable,
            "-m",
            "pytest",
            "-v",
            f"--html={report_file}",
            "--self-contained-html",
        ]
        if headed:
            cmd.append("--headed")
        if demo_mode:
            cmd.append("--demo")
            cmd.append("demo_mode/test_journey.py")
        else:
            cmd.append("tests/customer_journey/test_customer_journey.py")

        start_monotonic = time.monotonic()
        exit_code = -1
        process: subprocess.Popen | None = None

        try:
            process = subprocess.Popen(
                cmd,
                cwd=str(PROJECT_ROOT),
                env=env,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
            )
            with self._lock:
                self._active_process = process

            stdout_data, _ = process.communicate()
            exit_code = process.returncode
            total_duration = round(time.monotonic() - start_monotonic, 2)

            if results_file.exists():
                parsed = json.loads(results_file.read_text(encoding="utf-8"))
                tests = parsed.get("tests", run_info["tests"])
                overall_journey = parsed.get("overall_journey")
                if overall_journey is not None:
                    export_html_report(
                        tests,
                        report_file,
                        overall_journey,
                        screenshot_url_prefix=(
                            f"/api/test-runs/{run_id}/screenshots"
                        ),
                    )
            else:
                tests = run_info["tests"]
                overall_journey = None
                run_info["error"] = stdout_data[-1000:] if stdout_data else "Pytest exited without generating results."

            final_status = (
                "Failed"
                if overall_journey and overall_journey.get("status") == "Failed"
                else "Completed"
                if exit_code == 0
                else "Error"
            )
            with self._lock:
                run_info["status"] = final_status
                run_info["finished_at"] = datetime.now(timezone.utc).isoformat()
                run_info["duration"] = total_duration
                run_info["tests"] = tests
                run_info["overall_journey"] = overall_journey
                self._append_history(run_info, exit_code)
        except Exception as exc:
            with self._lock:
                run_info["status"] = "Error"
                run_info["finished_at"] = datetime.now(timezone.utc).isoformat()
                run_info["duration"] = round(time.monotonic() - start_monotonic, 2)
                run_info["error"] = str(exc)
        finally:
            if process is not None and process.poll() is None:
                process.terminate()
            with self._lock:
                self._active_process = None
                self._active_run_id = None

    def _append_history(self, run_info: dict, exit_code: int) -> None:
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        history = self.get_history()
        counts = self._compute_counts(run_info["tests"])
        history_entry = {
            "run_id": run_info["run_id"],
            "timestamp": run_info["started_at"],
            "finished_at": run_info["finished_at"],
            "status": run_info["status"],
            "exit_code": exit_code,
            "duration": run_info["duration"],
            "total": counts["total"],
            "passed": counts["passed"],
            "failed": counts["failed"],
            "skipped": counts["skipped"],
            "report_available": Path(run_info["report_path"]).exists(),
            "overall_status": run_info.get("overall_journey", {}).get("status"),
            "failed_stage": run_info.get("overall_journey", {}).get("failed_stage"),
        }
        history.insert(0, history_entry)
        HISTORY_FILE.write_text(json.dumps(history, indent=2), encoding="utf-8")

    @staticmethod
    def _compute_counts(tests: list[dict]) -> dict[str, int]:
        total = len(tests)
        passed = sum(1 for t in tests if t.get("status") in {"Passed", "PASS"})
        failed = sum(1 for t in tests if t.get("status") in {"Failed", "FAIL"})
        skipped = sum(1 for t in tests if t.get("status") in {"Skipped", "SKIPPED"})
        running = sum(1 for t in tests if t.get("status") == "Running")
        completed = passed + failed + skipped
        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "running": running,
            "completed": completed,
            "remaining": max(0, total - completed),
        }

    def get_run_status(self, run_id: str) -> dict | None:
        """Return live or completed run state by reading results.json if present."""
        with self._lock:
            run_info = self._runs.get(run_id)
            if run_info is not None:
                results_file = Path(run_info["results_file"])
                tests = run_info["tests"]
                overall_journey = run_info.get("overall_journey")
                if results_file.exists():
                    try:
                        parsed = json.loads(results_file.read_text(encoding="utf-8"))
                        tests = parsed.get("tests", tests)
                        overall_journey = parsed.get("overall_journey", overall_journey)
                    except json.JSONDecodeError:
                        pass
                counts = self._compute_counts(tests)
                elapsed = run_info["duration"]
                if run_info["status"] == "Running" and run_info["started_at"]:
                    started_dt = datetime.fromisoformat(run_info["started_at"])
                    elapsed = round((datetime.now(timezone.utc) - started_dt).total_seconds(), 1)
                return {
                    "run_id": run_id,
                    "status": run_info["status"],
                    "demo_mode": run_info.get("demo_mode", False),
                    "started_at": run_info["started_at"],
                    "finished_at": run_info["finished_at"],
                    "duration": elapsed,
                    "counts": counts,
                    "tests": tests,
                    "overall_journey": overall_journey,
                    "report_available": Path(run_info["report_path"]).exists(),
                    "overall_journey": run_info.get("overall_journey"),
                    "error": run_info.get("error"),
                }

        # Fallback: load persisted run from disk (e.g. after server restart)
        results_file = RUNS_REPORTS_DIR / run_id / "results.json"
        if not results_file.exists():
            return None
        parsed = json.loads(results_file.read_text(encoding="utf-8"))
        tests = parsed.get("tests", [])
        counts = self._compute_counts(tests)
        overall_journey = parsed.get("overall_journey")
        started_at = parsed.get("started_at")
        finished_at = parsed.get("finished_at")
        duration = 0.0
        if started_at and finished_at:
            duration = round(
                (datetime.fromisoformat(finished_at) - datetime.fromisoformat(started_at)).total_seconds(),
                2,
            )
        return {
            "run_id": run_id,
            "status": "Failed" if overall_journey and overall_journey.get("status") == "Failed" else "Completed",
            "demo_mode": False,
            "started_at": started_at,
            "finished_at": finished_at,
            "duration": duration,
            "counts": counts,
            "tests": tests,
            "report_available": (RUNS_REPORTS_DIR / run_id / "report.html").exists(),
            "overall_journey": overall_journey,
            "error": None,
        }

    def get_report_path(self, run_id: str) -> Path | None:
        safe_id = Path(run_id).name
        report_path = RUNS_REPORTS_DIR / safe_id / "report.html"
        return report_path if report_path.exists() else None

    def get_screenshots(self, run_id: str) -> list[dict]:
        safe_id = Path(run_id).name
        screenshots_dir = SCREENSHOTS_RUNS_DIR / safe_id
        if not screenshots_dir.exists():
            return []
        items = []
        for img in sorted(screenshots_dir.glob("*.png")):
            items.append(
                {
                    "filename": img.name,
                    "url": f"/api/test-runs/{safe_id}/screenshots/{img.name}",
                    "size_bytes": img.stat().st_size,
                }
            )
        return items

    def get_screenshot_file(self, run_id: str, filename: str) -> Path | None:
        safe_id = Path(run_id).name
        safe_name = Path(filename).name
        target = SCREENSHOTS_RUNS_DIR / safe_id / safe_name
        return target if target.exists() and target.suffix.lower() == ".png" else None

    def get_history(self) -> list[dict]:
        if not HISTORY_FILE.exists():
            return []
        try:
            return json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return []


run_manager = TestRunManager()
