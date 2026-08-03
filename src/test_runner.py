"""
ForgeMind Studio — test_runner.py

Phase 7, Step 25: Local test runner wrapper around pytest.

This module provides a clean CLI interface for running the project test suite.
It does NOT:
  - Train models
  - Generate text
  - Modify real project artifacts
  - Require GPU hardware

Run directly:
    python -m src.test_runner                  run full test suite
    python -m src.test_runner --smoke          run smoke tests only
    python -m src.test_runner --verbose        verbose output
    python -m src.test_runner --smoke --verbose
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from src.console import (
    print_error,
    print_info,
    print_success,
    print_warning,
    safe_print_step,
)
from src.paths import PROJECT_ROOT

# Smoke test files — fast, safe, no artifacts required
SMOKE_TEST_FILES = [
    "tests/test_imports.py",
    "tests/test_model_forward.py",
    "tests/test_cli_smoke.py",
]


def build_pytest_command(
    *,
    smoke_only: bool = False,
    verbose: bool = False,
) -> list[str]:
    """Build the pytest command list.

    Args:
        smoke_only: If True, run only the smoke test files.
        verbose:    If True, pass ``-v`` to pytest.

    Returns:
        list[str]: Command arguments for subprocess.
    """
    cmd = [sys.executable, "-m", "pytest"]

    if verbose:
        cmd.append("-v")

    cmd.append("-ra")   # show summary of all non-passed

    if smoke_only:
        cmd.extend(SMOKE_TEST_FILES)

    return cmd


def run_tests(
    *,
    smoke_only: bool = False,
    verbose: bool = False,
) -> int:
    """Run the test suite via pytest.

    Args:
        smoke_only: If True, run only smoke tests.
        verbose:    If True, enable verbose pytest output.

    Returns:
        int: pytest return code (0 = all passed or skipped).
    """
    safe_print_step("validation", "🛡️ ForgeMind Studio Test Runner")

    cmd = build_pytest_command(smoke_only=smoke_only, verbose=verbose)

    mode_label = "smoke tests" if smoke_only else "full test suite"
    print_info(f"Running {mode_label}…")
    print_info(f"Command: {' '.join(cmd)}")

    try:
        result = subprocess.run(cmd, cwd=PROJECT_ROOT)
        return_code = result.returncode
    except FileNotFoundError:
        print_error(
            "pytest could not be found.",
            tip="Install dependencies with:  pip install -r requirements.txt",
        )
        return 1
    except KeyboardInterrupt:
        print_warning("\nTest run interrupted by user (Ctrl+C).")
        return 1
    except Exception as exc:  # noqa: BLE001
        print_error(
            f"Test runner error: {exc}",
            tip="Run  python -m pytest  directly to see the raw output.",
        )
        return 1

    if return_code == 0:
        print_success("All tests passed (or were safely skipped).")
    elif return_code == 5:
        # pytest exit code 5 = no tests collected
        print_warning("No tests were collected. Check test file names and paths.")
    else:
        print_warning(
            f"Some tests failed (pytest exit code {return_code}). "
            "See output above for details."
        )

    return return_code


def main() -> int:
    """Entry point for  python -m src.test_runner.

    Returns:
        int: pytest return code.
    """
    parser = argparse.ArgumentParser(
        prog="python -m src.test_runner",
        description="ForgeMind Studio — Local Test Runner",
    )
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="run only smoke tests (fast, no artifacts required)",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="enable verbose pytest output",
    )
    args = parser.parse_args()

    return run_tests(smoke_only=args.smoke, verbose=args.verbose)


if __name__ == "__main__":
    raise SystemExit(main())
