"""Discover the ordered stages of the atomic end-to-end customer journey."""

import ast
from pathlib import Path

from utils.customer_journey import JOURNEY_STAGES


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
JOURNEY_TEST_FILE = PROJECT_ROOT / "tests" / "customer_journey" / "test_customer_journey.py"
DEMO_TEST_FILE = PROJECT_ROOT / "demo_mode" / "test_journey.py"


def discover_test_cases(demo_mode: bool = False) -> list[dict]:
    """Expose the 12 reported stages while pointing them to one atomic pytest test."""
    test_file = DEMO_TEST_FILE if demo_mode else JOURNEY_TEST_FILE
    if not test_file.exists():
        return []

    tree = ast.parse(test_file.read_text(encoding="utf-8"), filename=str(test_file))
    test_function = next(
        (
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
        ),
        None,
    )
    if test_function is None:
        return []

    relative_file = test_file.relative_to(PROJECT_ROOT).as_posix()
    actual_nodeid = f"{relative_file}::{test_function.name}"
    return [
        {
            "test_id": stage["test_id"],
            "name": stage["name"],
            "module": relative_file,
            "nodeid": f"{actual_nodeid}::{stage['test_id']}",
            "pytest_nodeid": actual_nodeid,
            "description": stage["description"],
            "expected_result": stage["expected_result"],
            "journey_stage": True,
        }
        for stage in JOURNEY_STAGES
    ]
