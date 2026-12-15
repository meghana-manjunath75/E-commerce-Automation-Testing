"""Visible Selenium demonstration runner for the 12-stage customer journey."""

import argparse
from pathlib import Path
import subprocess
import sys


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Demonstrate the 12-stage e-commerce journey in one visible Chrome session."
    )
    parser.add_argument("--typing-ms", type=int, default=80, help="Delay between keystrokes in ms (default: 80)")
    parser.add_argument("--pause-ms", type=int, default=600, help="Pause after each browser action in ms (default: 600)")
    parser.add_argument("--page-pause-ms", type=int, default=1200, help="Additional pause after navigation in ms")
    parser.add_argument("--result-hold-ms", type=int, default=1500, help="Pause after each journey stage in ms")
    parser.add_argument("--hold-ms", type=int, default=2000, help="Hold browser open after the journey in ms (default: 2000)")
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
        f"--page-pause-ms={args.page_pause_ms}",
        f"--result-hold-ms={args.result_hold_ms}",
        f"--hold-ms={args.hold_ms}",
    ]
    cmd.append("demo_mode/test_journey.py")

    print("=" * 64)
    print(" E-Commerce Selenium Visible Demo Runner")
    print(f" Pacing: typing={args.typing_ms}ms, pause={args.pause_ms}ms, hold={args.hold_ms}ms")
    print("=" * 64)

    result = subprocess.run(cmd, cwd=str(project_root))

    print("\n" + "=" * 64)
    print(" Generated Artifacts:")
    print("   JSON Results  : test-results/latest.json")
    print("   Journey Report: reports/customer_journey_report.html")
    print("   Excel Report  : reports/test_cases_results.xlsx")
    print("=" * 64)
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
