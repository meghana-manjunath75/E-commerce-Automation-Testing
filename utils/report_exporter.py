"""Exports structured JSON (test-results/latest.json) and Excel (.xlsx) test reports."""

from datetime import datetime, timezone
from html import escape
import json
import os
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill


def export_latest_json(
    records: list[dict[str, Any]],
    output_path: Path,
    overall_journey: dict[str, Any] | None = None,
) -> Path:
    """Write structured test execution results to test-results/latest.json."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total": len(records),
        "passed": sum(1 for r in records if r.get("status") in {"PASS", "Passed"}),
        "failed": sum(1 for r in records if r.get("status") in {"FAIL", "Failed"}),
        "error": sum(1 for r in records if r.get("status") == "ERROR"),
        "skipped": sum(1 for r in records if r.get("status") in {"SKIPPED", "Skipped"}),
        "total_duration": round(sum(float(r.get("duration", 0.0)) for r in records), 3),
        "test_cases": records,
    }
    if overall_journey is not None:
        summary["overall_journey"] = overall_journey
    output_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return output_path


def export_html_report(
    records: list[dict[str, Any]],
    output_path: Path,
    overall_journey: dict[str, Any],
    screenshot_url_prefix: str | None = None,
) -> Path:
    """Write an HTML report with per-stage outcomes and failure evidence."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for record in records:
        screenshot = record.get("screenshot_location")
        screenshot_href = ""
        if screenshot:
            if screenshot_url_prefix:
                screenshot_href = (
                    f"{screenshot_url_prefix.rstrip('/')}/"
                    f"{Path(str(screenshot)).name}"
                )
            else:
                screenshot_path = Path(__file__).resolve().parent.parent / str(screenshot)
                screenshot_href = Path(
                    os.path.relpath(screenshot_path, output_path.parent.resolve())
                ).as_posix()
        screenshot_html = (
            f'<a href="{escape(screenshot_href, quote=True)}">View screenshot</a>'
            if screenshot_href
            else "-"
        )
        steps = "<br>".join(escape(str(step)) for step in record.get("steps_executed", []))
        rows.append(
            "<tr>"
            f"<td>{escape(str(record.get('test_case_id', '')))}</td>"
            f"<td>{escape(str(record.get('name', '')))}<br><small>{escape(str(record.get('description', '')))}</small></td>"
            f"<td>{escape(str(record.get('status', '')))}</td>"
            f"<td>{float(record.get('duration', 0.0)):.3f}s</td>"
            f"<td>{escape(str(record.get('expected_result', '')))}</td>"
            f"<td>{escape(str(record.get('actual_result', '')))}<br>{escape(str(record.get('error_message', '')))}</td>"
            f"<td>{steps or '—'}</td><td>{screenshot_html}</td></tr>"
        )
    failure = overall_journey.get("failure_reason") or "None"
    failed_stage = overall_journey.get("failed_stage") or "None"
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Customer Journey Test Report</title>
<style>
body{{font:14px/1.5 Segoe UI,Arial,sans-serif;margin:32px;color:#172033}}h1{{margin-bottom:4px}}
.summary{{display:flex;gap:24px;flex-wrap:wrap;padding:16px;background:#f3f5f9;border-radius:8px}}
table{{border-collapse:collapse;width:100%;margin-top:24px}}th,td{{border:1px solid #d8deea;padding:10px;text-align:left;vertical-align:top}}
th{{background:#1e3a8a;color:white}}small{{color:#536078}}a{{color:#174ea6}}
</style></head><body>
<h1>Customer Journey Execution Report</h1>
<p>One newly registered customer, one browser session, and one ordered end-to-end run.</p>
<div class="summary"><strong>Overall: {escape(str(overall_journey.get('status', 'Unknown')))}</strong>
<span>Duration: {float(overall_journey.get('duration', 0.0)):.3f}s</span>
<span>Failed stage: {escape(str(failed_stage))}</span>
<span>Failure reason: {escape(str(failure))}</span></div>
<table><thead><tr><th>ID</th><th>Journey stage</th><th>Status</th><th>Duration</th><th>Expected</th><th>Actual / failure</th><th>Executed steps</th><th>Evidence</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>
</body></html>"""
    output_path.write_text(page, encoding="utf-8")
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
        "Passed": PatternFill(start_color="DCFCE7", end_color="DCFCE7", fill_type="solid"),
        "FAIL": PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid"),
        "Failed": PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid"),
        "ERROR": PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid"),
        "SKIPPED": PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid"),
        "Skipped": PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid"),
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
