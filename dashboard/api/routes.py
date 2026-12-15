"""FastAPI routes for the AI-Powered Natural Language Web Testing Agent & Pytest Suite."""

import asyncio
import json
import os

from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel

from agent.execution_service import agent_service
from agent.planner import generate_test_plan
from agent.schemas import ExecuteRequest, PlanRequest
from dashboard.services.test_discovery import discover_test_cases
from dashboard.services.test_runner import run_manager
from utils.config_reader import ConfigReader

router = APIRouter(prefix="/api", tags=["ai-testing-agent"])


class RunTestsRequest(BaseModel):
    headed: bool = True
    nodeid: str | None = None
    demo_mode: bool = False


# --- AI Natural Language Testing Agent Endpoints ---


@router.get("/agent/status")
def get_agent_status() -> dict:
    """Return planner mode (LLM vs rule-based fallback) without exposing API keys."""
    has_key = bool(
        os.environ.get("LLM_API_KEY")
        or os.environ.get("OPENAI_API_KEY")
        or os.environ.get("GEMINI_API_KEY")
    )
    return {
        "llm_configured": has_key,
        "planner_mode": "llm" if has_key else "rule_based_fallback",
        "model": os.environ.get("LLM_MODEL", "gpt-4o-mini") if has_key else None,
    }


@router.post("/plan")
def create_test_plan(req: PlanRequest) -> dict:
    """Convert a natural-language testing prompt into a validated structured TestPlan."""
    if not (req.website_url.startswith("http://") or req.website_url.startswith("https://")):
        raise HTTPException(
            status_code=400,
            detail="Website URL must start with http:// or https://",
        )
    plan = generate_test_plan(
        website_url=req.website_url.strip(),
        prompt=req.prompt.strip(),
        expected_behavior=req.expected_behavior.strip(),
        test_data=req.test_data,
    )
    return {"plan": plan.model_dump()}


@router.post("/execute", status_code=202)
def execute_test_plan(req: ExecuteRequest) -> dict:
    """Execute the approved structured TestPlan in a real Chrome browser."""
    started, message, execution_id = agent_service.start_execution(req)
    if not started:
        raise HTTPException(status_code=409, detail=message)
    return {"execution_id": execution_id, "status": "Running", "message": message}


@router.get("/execution/{execution_id}")
def get_execution_status(execution_id: str) -> dict:
    """Return current execution status, steps, assertions, and final verdict."""
    rec = agent_service.get_execution(execution_id)
    if rec is None:
        raise HTTPException(status_code=404, detail=f"Execution '{execution_id}' not found.")
    return rec


@router.get("/execution/{execution_id}/stream")
async def stream_execution_updates(execution_id: str):
    """Server-Sent Events (SSE) stream of live browser execution updates."""
    if agent_service.get_execution(execution_id) is None:
        raise HTTPException(status_code=404, detail=f"Execution '{execution_id}' not found.")

    async def event_generator():
        while True:
            rec = agent_service.get_execution(execution_id)
            if rec is None:
                break
            yield f"data: {json.dumps(rec)}\n\n"
            if rec.get("status") != "Running":
                break
            await asyncio.sleep(0.8)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


@router.get("/execution/{execution_id}/logs")
def get_execution_logs(execution_id: str) -> dict:
    """Return structured browser execution logs."""
    rec = agent_service.get_execution(execution_id)
    if rec is None:
        raise HTTPException(status_code=404, detail=f"Execution '{execution_id}' not found.")
    return {"execution_id": execution_id, "logs": rec.get("logs", [])}


@router.get("/execution/{execution_id}/screenshots")
def get_execution_screenshots(execution_id: str) -> dict:
    """Return screenshots captured during execution."""
    rec = agent_service.get_execution(execution_id)
    if rec is None:
        raise HTTPException(status_code=404, detail=f"Execution '{execution_id}' not found.")
    return {"execution_id": execution_id, "screenshots": rec.get("screenshots", [])}


@router.get("/execution/{execution_id}/screenshots/{filename}")
def serve_execution_screenshot(execution_id: str, filename: str):
    """Serve a specific execution screenshot PNG."""
    file_path = agent_service.get_screenshot_file(execution_id, filename)
    if file_path is None:
        raise HTTPException(status_code=404, detail="Screenshot not found.")
    return FileResponse(path=file_path, media_type="image/png")


@router.get("/execution/{execution_id}/report")
def get_execution_html_report(execution_id: str, download: bool = Query(default=False)):
    """Serve or download the generated HTML report for an execution."""
    report_path = agent_service.get_report_file(execution_id)
    if report_path is None:
        raise HTTPException(status_code=404, detail="HTML report not available for this execution.")
    if download:
        return FileResponse(
            path=report_path,
            media_type="text/html",
            filename=f"{execution_id}_report.html",
        )
    return FileResponse(path=report_path, media_type="text/html")


@router.get("/history")
def get_execution_history() -> dict:
    """Return persisted past AI agent executions."""
    history = agent_service.get_history()
    return {"total_executions": len(history), "history": history}


# --- Preserved Existing Pytest Regression Suite Endpoints ---


@router.get("/project")
def get_project_info() -> dict:
    data = ConfigReader.load_test_data()
    browser = data.get("browser", {})
    cases = discover_test_cases()
    return {
        "project_name": "E-Commerce Selenium Automation",
        "target_website": data.get("base_url"),
        "framework": "Selenium WebDriver (POM)",
        "test_runner": "Pytest + pytest-html",
        "browser": browser.get("name", "chrome").title(),
        "headless": browser.get("headless", True),
        "window_width": browser.get("window_width"),
        "window_height": browser.get("window_height"),
        "explicit_wait_seconds": browser.get("explicit_wait_seconds"),
        "total_tests": len(cases),
        "is_running": run_manager.is_running(),
        "active_run_id": run_manager.get_active_run_id(),
    }


@router.get("/test-cases")
def get_test_cases() -> dict:
    cases = discover_test_cases()
    return {"total": len(cases), "test_cases": cases}


@router.post("/run-tests", status_code=202)
def start_test_run(payload: RunTestsRequest | None = None) -> dict:
    headed = payload.headed if payload else True
    nodeid = payload.nodeid if payload else None
    demo_mode = payload.demo_mode if payload else False
    if demo_mode and nodeid:
        raise HTTPException(status_code=400, detail="Continuous demo mode cannot run a single test case.")
    started, message, run_id = run_manager.start_run(
        headed=headed,
        nodeid=nodeid,
        demo_mode=demo_mode,
    )
    if not started:
        raise HTTPException(status_code=409, detail=message)
    return {"run_id": run_id, "status": "Running", "message": message}


@router.get("/test-runs/history")
def get_test_run_history() -> dict:
    return {"total_runs": len(run_manager.get_history()), "history": run_manager.get_history()}


@router.get("/latest-results")
def get_latest_results() -> dict:
    from pathlib import Path

    project_root = Path(__file__).resolve().parent.parent.parent
    results_path = project_root / "test-results" / "latest.json"
    journey_report = project_root / "reports" / "customer_journey_report.html"
    if not results_path.exists():
        return {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 0,
            "test_cases": [],
            "report_available": journey_report.exists(),
            "report_url": "/reports/customer_journey_report.html",
        }
    try:
        results = json.loads(results_path.read_text(encoding="utf-8"))
        results["report_available"] = journey_report.exists()
        results["report_url"] = "/reports/customer_journey_report.html"
        return results
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Latest JSON results are invalid.")


@router.get("/test-runs/{run_id}")
def get_test_run_status(run_id: str) -> dict:
    status = run_manager.get_run_status(run_id)
    if status is None:
        raise HTTPException(status_code=404, detail=f"Test run '{run_id}' not found.")
    return status


@router.get("/test-runs/{run_id}/report")
def get_test_run_report(run_id: str, download: bool = Query(default=False)):
    report_path = run_manager.get_report_path(run_id)
    if report_path is None:
        raise HTTPException(status_code=404, detail="HTML report not available.")
    if download:
        return FileResponse(path=report_path, media_type="text/html", filename=f"{run_id}_report.html")
    return FileResponse(path=report_path, media_type="text/html")


@router.get("/test-runs/{run_id}/screenshots")
def get_test_run_screenshots(run_id: str) -> dict:
    screenshots = run_manager.get_screenshots(run_id)
    if run_manager.get_run_status(run_id) is None:
        raise HTTPException(status_code=404, detail=f"Test run '{run_id}' not found.")
    return {"run_id": run_id, "screenshots": screenshots}


@router.get("/test-runs/{run_id}/screenshots/{filename}")
def get_test_run_screenshot(run_id: str, filename: str):
    screenshot_path = run_manager.get_screenshot_file(run_id, filename)
    if screenshot_path is None:
        raise HTTPException(status_code=404, detail="Screenshot not found.")
    return FileResponse(path=screenshot_path, media_type="image/png")
