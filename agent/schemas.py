"""Pydantic schemas for the AI-Powered Natural Language Web Testing Agent."""

from typing import Any, Literal
from pydantic import BaseModel, Field

SafeActionType = Literal[
    "open_url",
    "inspect_page",
    "fill_form",
    "fill_field",
    "select_option",
    "click_element",
    "submit_form",
    "wait_for_transition",
    "read_visible_text",
    "check_validation_message",
    "assert_text_present",
    "assert_text_absent",
    "assert_url_contains",
    "assert_title_contains",
    "take_screenshot",
]


class BrowserAction(BaseModel):
    """A single restricted, safe browser action in a generated test plan."""

    step_number: int = Field(..., ge=1)
    action: SafeActionType
    target: str = Field(default="", description="URL, field label/name, button text, or selector hint")
    value: str = Field(default="", description="Input value, expected text, or wait condition")
    description: str = Field(..., description="Human-readable explanation of this step")


class TestPlan(BaseModel):
    """Validated structured test plan produced by the AI or rule-based planner."""

    objective: str
    target_url: str
    preconditions: list[str] = Field(default_factory=list)
    form_fields: list[str] = Field(default_factory=list)
    test_data: dict[str, Any] = Field(default_factory=dict)
    browser_actions: list[BrowserAction] = Field(..., min_length=1)
    expected_outcomes: list[str] = Field(default_factory=list)
    validation_rules: list[str] = Field(default_factory=list)
    cleanup_requirements: list[str] = Field(default_factory=list)
    planner_mode: Literal["llm", "rule_based_fallback"] = "rule_based_fallback"
    planner_note: str = ""


class PlanRequest(BaseModel):
    """API request payload for POST /api/plan."""

    website_url: str = Field(..., min_length=1)
    prompt: str = Field(..., min_length=3)
    expected_behavior: str = ""
    test_data: dict[str, Any] = Field(default_factory=dict)


class ExecuteRequest(BaseModel):
    """API request payload for POST /api/execute."""

    website_url: str = Field(..., min_length=1)
    prompt: str = Field(..., min_length=3)
    expected_behavior: str = ""
    plan: TestPlan
    headed: bool = False


class AssertionResult(BaseModel):
    """Outcome of a single observable assertion."""

    rule: str
    passed: bool
    evidence: str


class StepExecutionRecord(BaseModel):
    """Execution outcome of a single BrowserAction."""

    step_number: int
    action: str
    description: str
    status: Literal["Pending", "Running", "Passed", "Failed", "Error", "Skipped"]
    duration: float = 0.0
    details: str = ""


class LogEntry(BaseModel):
    """Structured browser execution log entry."""

    timestamp: str
    level: Literal["INFO", "SUCCESS", "WARNING", "ERROR"]
    step_number: int | None = None
    message: str
