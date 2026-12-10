"""Exports structured JSON (test-results/latest.json) and Excel (.xlsx) test reports."""

from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill


def export_latest_json(records: list[dict[str, Any]], output_path: Path) -> Path:
    """Write structured test execution results to test-results/latest.json."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total": len(records),
        "passed": sum(1 for r in records if r.get("status") == "PASS"),
        "failed": sum(1 for r in records if r.get("status") == "FAIL"),
        "error": sum(1 for r in records if r.get("status") == "ERROR"),
        "skipped": sum(1 for r in records if r.get("status") == "SKIPPED"),
        "total_duration": round(sum(float(r.get("duration", 0.0)) for r in records), 3),
        "test_cases": records,
    }
    output_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return output_path


def export_excel_workbook(records: list[dict[str, Any]], output_path: Path) -> Path:
    """Generate an Excel workbook documenting test cases, steps, expected & actual results."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    ws = wb.active
    ws.title = "Test Case Results"

    headers = [
        "Test Case ID",
        "Test Description",
        "Preconditions",
        "Input Data",
        "Steps Executed",
        "Expected Result",
        "Actual Result",
        "Assertion Result",
        "Duration (s)",
        "Screenshot Location",
        "Status",
    ]
    ws.append(headers)

    header_fill = PatternFill(start_color="1E3A8A", end_color="1E3A8A", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

    status_fills = {
        "PASS": PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid"),
        "FAIL": PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid"),
        "ERROR": PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid"),
        "SKIPPED": PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid"),
    }

    for row_idx, rec in enumerate(records, start=2):
        steps_text = "\n".join(rec.get("steps_executed", [])) or "-"
        input_text = json.dumps(rec.get("input_data", {}))
        row_values = [
            rec.get("test_case_id", ""),
            rec.get("description", ""),
            rec.get("preconditions", ""),
            input_text,
            steps_text,
            rec.get("expected_result", ""),
            rec.get("actual_result", ""),
            rec.get("assertion_result", ""),
            rec.get("duration", 0.0),
            rec.get("screenshot_location") or "None",
            rec.get("status", ""),
        ]
        ws.append(row_values)

        for col_idx in range(1, len(headers) + 1):
            ws.cell(row=row_idx, column=col_idx).alignment = Alignment(vertical="top", wrap_text=True)

        status_cell = ws.cell(row=row_idx, column=len(headers))
        status_cell.font = Font(bold=True)
        if rec.get("status") in status_fills:
            status_cell.fill = status_fills[rec["status"]]

    col_widths = [14, 34, 28, 28, 42, 34, 34, 26, 14, 32, 12]
    for idx, width in enumerate(col_widths, start=1):
        col_letter = ws.cell(row=1, column=idx).column_letter
        ws.column_dimensions[col_letter].width = width

    wb.save(output_path)
    return output_path
