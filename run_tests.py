"""Fast headless Pytest + Selenium test suite runner."""

import argparse
from pathlib import Path
import subprocess
import sys


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run the full e-commerce Selenium test suite in fast headless Chrome."
    )
    parser.add_argument("-k", dest="keyword", default=None, help="Optional pytest -k filter expression")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "-v",
        "--html=reports/report.html",
        "--self-contained-html",
    ]
    if args.keyword:
        cmd.extend(["-k", args.keyword])

    result = subprocess.run(cmd, cwd=str(project_root))
    print("\nArtifacts generated:")
    print("  - test-results/latest.json")
    print("  - reports/report.html")
    print("  - reports/test_cases_results.xlsx")
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
