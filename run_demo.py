"""Visible Selenium demonstration runner (Stillroom-style slow paced execution)."""

import argparse
from pathlib import Path
import subprocess
import sys


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run the 12 e-commerce Selenium tests in a visible Chrome browser with demo pacing."
    )
    parser.add_argument("--typing-ms", type=int, default=80, help="Delay between keystrokes in ms (default: 80)")
    parser.add_argument("--pause-ms", type=int, default=600, help="Pause after each browser action in ms (default: 600)")
    parser.add_argument("--hold-ms", type=int, default=2000, help="Hold browser open after each test in ms (default: 2000)")
    parser.add_argument("-k", dest="keyword", default=None, help="Optional pytest -k filter expression")
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parent
    cmd = [
        sys.executable,
        "-m",
        "pytest",
        "-v",
        "-s",
        "--headed",
        "--demo",
        f"--typing-ms={args.typing_ms}",
        f"--pause-ms={args.pause_ms}",
        f"--hold-ms={args.hold_ms}",
        "--html=reports/report.html",
        "--self-contained-html",
    ]
    if args.keyword:
        cmd.extend(["-k", args.keyword])

    print("=" * 64)
    print(" E-Commerce Selenium Visible Demo Runner")
    print(f" Pacing: typing={args.typing_ms}ms, pause={args.pause_ms}ms, hold={args.hold_ms}ms")
    print("=" * 64)

    result = subprocess.run(cmd, cwd=str(project_root))

    print("\n" + "=" * 64)
    print(" Generated Artifacts:")
    print("   JSON Results  : test-results/latest.json")
    print("   HTML Report   : reports/report.html")
    print("   Excel Report  : reports/test_cases_results.xlsx")
    print("=" * 64)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
