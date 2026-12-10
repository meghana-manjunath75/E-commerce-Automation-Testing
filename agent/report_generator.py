"""Generates a self-contained HTML test report for each prompt-driven execution."""

from html import escape
from pathlib import Path


def generate_execution_html_report(record: dict, output_path: Path) -> Path:
    """Write a clean, self-contained HTML report for an execution record."""
    verdict = escape(str(record.get("verdict", "PENDING")))
    verdict_color = {
        "PASS": "#16a34a",
        "FAIL": "#dc2626",
        "ERROR": "#dc2626",
        "BLOCKED": "#d97706",
    }.get(verdict, "#475569")

    steps_rows = "\n".join(
        f"<tr>"
        f"<td>{s.get('step_number')}</td>"
        f"<td><code>{escape(str(s.get('action', '')))}</code></td>"
        f"<td>{escape(str(s.get('description', '')))}</td>"
        f"<td><strong>{escape(str(s.get('status', '')))}</strong></td>"
        f"<td>{s.get('duration', 0.0)}s</td>"
        f"<td>{escape(str(s.get('details', '')))}</td>"
        f"</tr>"
        for s in record.get("execution_steps", [])
    )

    assertion_rows = "\n".join(
        f"<tr>"
        f"<td>{escape(str(a.get('rule', '')))}</td>"
        f"<td><strong>{'PASS' if a.get('passed') else 'FAIL'}</strong></td>"
        f"<td>{escape(str(a.get('evidence', '')))}</td>"
        f"</tr>"
        for a in record.get("assertion_results", [])
    ) or "<tr><td colspan='3'>No explicit assertions recorded.</td></tr>"

    logs_text = "\n".join(
        f"[{escape(str(l.get('timestamp', '')))}] [{escape(str(l.get('level', '')))}] {escape(str(l.get('message', '')))}"
        for l in record.get("logs", [])
    )

    screenshots_list = "\n".join(
        f"<li><code>{escape(str(sc.get('filename', '')))}</code> — {escape(str(sc.get('label', '')))}</li>"
        for sc in record.get("screenshots", [])
    ) or "<li>None</li>"

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>Test Report - {escape(str(record.get('execution_id', '')))}</title>
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; margin: 32px; color: #0f172a; background: #f8fafc; }}
    .card {{ background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 20px; margin-bottom: 20px; }}
    h1 {{ margin-top: 0; font-size: 22px; }}
    h2 {{ font-size: 16px; margin-top: 0; border-bottom: 1px solid #e2e8f0; padding-bottom: 8px; }}
    .badge {{ display: inline-block; padding: 4px 12px; border-radius: 999px; color: #fff; font-weight: 700; background: {verdict_color}; }}
    table {{ width: 100%; border-collapse: collapse; font-size: 13px; }}
    th, td {{ text-align: left; padding: 8px 10px; border-bottom: 1px solid #e2e8f0; vertical-align: top; }}
    th {{ background: #f1f5f9; }}
    pre {{ background: #0f172a; color: #e2e8f0; padding: 14px; border-radius: 8px; overflow-x: auto; font-size: 12px; }}
  </style>
</head>
<body>
  <div class="card">
    <h1>AI Web Testing Agent — Execution Report <span class="badge">{verdict}</span></h1>
    <p><strong>Execution ID:</strong> <code>{escape(str(record.get('execution_id', '')))}</code></p>
    <p><strong>Target Website URL:</strong> {escape(str(record.get('website_url', '')))}</p>
    <p><strong>User Prompt:</strong> {escape(str(record.get('user_prompt', '')))}</p>
    <p><strong>Expected Behavior:</strong> {escape(str(record.get('expected_result', '')))}</p>
    <p><strong>Actual Observed Behavior:</strong> {escape(str(record.get('actual_result', '')))}</p>
    <p><strong>Duration:</strong> {record.get('duration', 0.0)}s</p>
  </div>

  <div class="card">
    <h2>Assertion Results</h2>
    <table>
      <thead><tr><th>Rule</th><th>Result</th><th>Evidence</th></tr></thead>
      <tbody>{assertion_rows}</tbody>
    </table>
  </div>

  <div class="card">
    <h2>Execution Steps</h2>
    <table>
      <thead><tr><th>#</th><th>Action</th><th>Description</th><th>Status</th><th>Duration</th><th>Details</th></tr></thead>
      <tbody>{steps_rows}</tbody>
    </table>
  </div>

  <div class="card">
    <h2>Captured Screenshots</h2>
    <ul>{screenshots_list}</ul>
  </div>

  <div class="card">
    <h2>Browser Execution Logs</h2>
    <pre>{logs_text}</pre>
  </div>
</body>
</html>
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html_content, encoding="utf-8")
    return output_path
