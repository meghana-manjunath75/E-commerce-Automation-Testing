"""FastAPI application entry point for the QA Automation Dashboard."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from dashboard.api.routes import router as api_router

DASHBOARD_DIR = Path(__file__).resolve().parent
STATIC_DIR = DASHBOARD_DIR / "static"
TEMPLATES_DIR = DASHBOARD_DIR / "templates"

app = FastAPI(
    title="E-Commerce Selenium Automation Dashboard",
    description="Web-based QA dashboard executing real Pytest + Selenium tests.",
    version="1.0.0",
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.mount("/reports", StaticFiles(directory=str(DASHBOARD_DIR.parent / "reports")), name="reports")
app.mount("/test-results", StaticFiles(directory=str(DASHBOARD_DIR.parent / "test-results")), name="test-results")
app.include_router(api_router)


@app.get("/", include_in_schema=False)
def serve_dashboard():
    """Serve the main single-page QA dashboard."""
    return FileResponse(TEMPLATES_DIR / "index.html")
