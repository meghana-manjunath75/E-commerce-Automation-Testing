"""Fast headless Pytest + Selenium test suite runner."""

import argparse
from pathlib import Path
import subprocess
import sys


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run the complete 12-stage e-commerce customer journey in Chrome."
    )
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "-v",
    ]
    cmd.append("tests/customer_journey/test_customer_journey.py")

    result = subprocess.run(cmd, cwd=str(project_root))
    print("\nArtifacts generated:")
    print("  - test-results/latest.json")
    print("  - reports/customer_journey_report.html")
    print("  - reports/test_cases_results.xlsx")
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
