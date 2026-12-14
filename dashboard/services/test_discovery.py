"""Service for discovering implemented pytest test cases in tests/."""

import ast
from pathlib import Path
import re

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
TESTS_DIR = PROJECT_ROOT / "tests"
DEMO_TEST_FILE = PROJECT_ROOT / "demo_mode" / "test_journey.py"


def _extract_test_id(func_name: str) -> str:
    match = re.search(r"(tc|shop)(\d+)", func_name, re.IGNORECASE)
    if not match:
        return func_name
    prefix = "SHOP" if match.group(1).casefold() == "shop" else "TC"
    return f"{prefix}{match.group(2).zfill(2)}"


def discover_test_cases(demo_mode: bool = False) -> list[dict]:
    """Inspect the independent suite or ordered presentation flow for test metadata."""
    cases: list[dict] = []
    if demo_mode:
        test_files = [DEMO_TEST_FILE] if DEMO_TEST_FILE.exists() else []
    else:
        if not TESTS_DIR.exists():
            return cases
        test_files = sorted(TESTS_DIR.glob("test_*.py"))

    for test_file in test_files:
        tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=str(test_file))
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                doc = ast.get_docstring(node) or ""
                first_line = doc.strip().splitlines()[0] if doc.strip() else ""
                relative_file = test_file.relative_to(PROJECT_ROOT).as_posix()
                cases.append(
                    {
                        "test_id": _extract_test_id(node.name),
                        "name": node.name,
                        "module": relative_file,
                        "nodeid": f"{relative_file}::{node.name}",
                        "description": first_line,
                    }
                )

    if not demo_mode:
        cases.sort(key=lambda item: int(item["test_id"][2:]))
    return cases
