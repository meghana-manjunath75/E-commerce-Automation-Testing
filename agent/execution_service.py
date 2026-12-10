"""Background execution manager for AI-driven Selenium test plans."""

from datetime import datetime, timezone
import json
from pathlib import Path
import threading
import uuid

from agent.browser_engine import DynamicBrowserEngine
from agent.report_generator import generate_execution_html_report
from agent.schemas import ExecuteRequest, TestPlan

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_ROOT / "reports"
AGENT_RUNS_DIR = REPORTS_DIR / "agent_runs"
AGENT_SCREENSHOTS_DIR = PROJECT_ROOT / "screenshots" / "agent"
AGENT_HISTORY_FILE = REPORTS_DIR / "agent_history.json"


class AgentExecutionService:
    """Coordinates live background Selenium executions, logs, screenshots, and history."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._active_execution_id: str | None = None
        self._executions: dict[str, dict] = {}

    def start_execution(self, req: ExecuteRequest) -> tuple[bool, str, str | None]:
        with self._lock:
            if self._active_execution_id is not None:
                return (
                    False,
                    f"Execution '{self._active_execution_id}' is already in progress.",
                    self._active_execution_id,
                )

            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            execution_id = f"exec_{ts}_{uuid.uuid4().hex[:6]}"
            run_dir = AGENT_RUNS_DIR / execution_id
            screenshots_dir = AGENT_SCREENSHOTS_DIR / execution_id
            run_dir.mkdir(parents=True, exist_ok=True)
            screenshots_dir.mkdir(parents=True, exist_ok=True)

            initial_steps = [
                {
                    "step_number": a.step_number,
                    "action": a.action,
                    "description": a.description,
                    "status": "Pending",
                    "duration": 0.0,
                    "details": "",
                }
                for a in req.plan.browser_actions
            ]

            record = {
                "execution_id": execution_id,
                "status": "Running",
                "verdict": "PENDING",
                "started_at": datetime.now(timezone.utc).isoformat(),
                "finished_at": None,
                "duration": 0.0,
                "website_url": req.website_url,
                "user_prompt": req.prompt,
                "expected_result": req.expected_behavior or "; ".join(req.plan.expected_outcomes),
                "actual_result": "Execution in progress...",
                "generated_plan": req.plan.model_dump(),
                "execution_steps": initial_steps,
                "assertion_results": [],
                "observed_elements": [],
                "screenshots": [],
                "logs": [],
            }
            self._executions[execution_id] = record
            self._active_execution_id = execution_id
            self._persist_record(record)

        thread = threading.Thread(
            target=self._run_in_background,
            args=(execution_id, req.plan, req.headed),
            daemon=True,
        )
        thread.start()
        return True, "Dynamic browser execution started.", execution_id

    def _run_in_background(self, execution_id: str, plan: TestPlan, headed: bool) -> None:
        screenshots_dir = AGENT_SCREENSHOTS_DIR / execution_id

        def on_live_update() -> None:
            with self._lock:
                rec = self._executions.get(execution_id)
                if rec is not None:
                    rec["execution_steps"] = [s.model_dump() for s in engine.steps]
                    rec["logs"] = [l.model_dump() for l in engine.logs]
                    rec["screenshots"] = list(engine.screenshots)
                    rec["observed_elements"] = list(engine.observed_elements)
                    rec["assertion_results"] = [a.model_dump() for a in engine.assertions]

        engine = DynamicBrowserEngine(
            execution_id=execution_id,
            screenshots_dir=screenshots_dir,
            headed=headed,
            on_update=on_live_update,
        )

        try:
            result = engine.execute_plan(plan)
            with self._lock:
                rec = self._executions[execution_id]
                rec["status"] = "Completed"
                rec["finished_at"] = datetime.now(timezone.utc).isoformat()
                rec.update(result)
                report_file = AGENT_RUNS_DIR / execution_id / "report.html"
                generate_execution_html_report(rec, report_file)
                rec["report_available"] = report_file.exists()
                self._persist_record(rec)
                self._append_history(rec)
        except Exception as exc:
            with self._lock:
                rec = self._executions[execution_id]
                rec["status"] = "Completed"
                rec["verdict"] = "ERROR"
                rec["finished_at"] = datetime.now(timezone.utc).isoformat()
                rec["actual_result"] = f"Unhandled execution error: {exc}"
                self._persist_record(rec)
                self._append_history(rec)
        finally:
            with self._lock:
                self._active_execution_id = None

    def _persist_record(self, record: dict) -> None:
        run_dir = AGENT_RUNS_DIR / record["execution_id"]
        run_dir.mkdir(parents=True, exist_ok=True)
        (run_dir / "result.json").write_text(json.dumps(record, indent=2), encoding="utf-8")

    def _append_history(self, record: dict) -> None:
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        history = self.get_history()
        history.insert(
            0,
            {
                "execution_id": record["execution_id"],
                "timestamp": record["started_at"],
                "website_url": record["website_url"],
                "user_prompt": record["user_prompt"],
                "verdict": record["verdict"],
                "duration": record["duration"],
                "screenshot_count": len(record.get("screenshots", [])),
            },
        )
        AGENT_HISTORY_FILE.write_text(json.dumps(history, indent=2), encoding="utf-8")

    def get_execution(self, execution_id: str) -> dict | None:
        with self._lock:
            if execution_id in self._executions:
                return dict(self._executions[execution_id])

        safe_id = Path(execution_id).name
        result_file = AGENT_RUNS_DIR / safe_id / "result.json"
        if result_file.exists():
            return json.loads(result_file.read_text(encoding="utf-8"))
        return None

    def get_screenshot_file(self, execution_id: str, filename: str) -> Path | None:
        safe_id = Path(execution_id).name
        safe_name = Path(filename).name
        path = AGENT_SCREENSHOTS_DIR / safe_id / safe_name
        return path if path.exists() and path.suffix.lower() == ".png" else None

    def get_report_file(self, execution_id: str) -> Path | None:
        safe_id = Path(execution_id).name
        path = AGENT_RUNS_DIR / safe_id / "report.html"
        return path if path.exists() else None

    def get_history(self) -> list[dict]:
        if not AGENT_HISTORY_FILE.exists():
            return []
        try:
            return json.loads(AGENT_HISTORY_FILE.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return []


agent_service = AgentExecutionService()
