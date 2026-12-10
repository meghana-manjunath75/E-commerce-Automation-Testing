"""Service for discovering implemented pytest test cases in tests/."""

import ast
from pathlib import Path
import re

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
TESTS_DIR = PROJECT_ROOT / "tests"


def _extract_test_id(func_name: str) -> str:
    match = re.search(r"tc(\d+)", func_name, re.IGNORECASE)
    return f"TC{match.group(1).zfill(2)}" if match else func_name


def discover_test_cases() -> list[dict]:
    """Inspect tests/test_*.py files and return metadata for all test_* functions."""
    cases: list[dict] = []
    if not TESTS_DIR.exists():
        return cases

    for test_file in sorted(TESTS_DIR.glob("test_*.py")):
        tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=str(test_file))
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                doc = ast.get_docstring(node) or ""
                first_line = doc.strip().splitlines()[0] if doc.strip() else ""
                cases.append(
                    {
                        "test_id": _extract_test_id(node.name),
                        "name": node.name,
                        "module": f"tests/{test_file.name}",
                        "nodeid": f"tests/{test_file.name}::{node.name}",
                        "description": first_line,
                    }
                )

    cases.sort(key=lambda item: item["test_id"])
    return cases
