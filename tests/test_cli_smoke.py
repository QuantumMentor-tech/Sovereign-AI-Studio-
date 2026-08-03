"""
ForgeMind Studio — tests/test_cli_smoke.py

Safe CLI smoke tests using subprocess for commands that are read-only,
non-interactive, and complete in under 30 seconds.

Never tests:  --mode train, --generate, --interactive, --export-diagnostics
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_command(args: list[str], timeout: int = 30) -> subprocess.CompletedProcess:
    """Run a command with project root as cwd and capture output."""
    return subprocess.run(
        [sys.executable, *args],
        cwd=PROJECT_ROOT,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        timeout=timeout,
    )


# ---------------------------------------------------------------------------
# main.py smoke tests
# ---------------------------------------------------------------------------


def test_main_help_exits_zero():
    """python main.py --help must exit with code 0."""
    result = run_command(["main.py", "--help"])
    assert result.returncode == 0, (
        f"--help returned {result.returncode}\nstderr: {result.stderr[:500]}"
    )


def test_main_status_exits_zero():
    """python main.py --status must exit with code 0."""
    result = run_command(["main.py", "--status"])
    assert result.returncode == 0, (
        f"--status returned {result.returncode}\nstderr: {result.stderr[:500]}"
    )


def test_main_version_exits_zero():
    """python main.py --version must exit with code 0."""
    result = run_command(["main.py", "--version"])
    assert result.returncode == 0, (
        f"--version returned {result.returncode}\nstderr: {result.stderr[:500]}"
    )


def test_main_dashboard_exits_zero():
    """python main.py --dashboard must exit with code 0."""
    result = run_command(["main.py", "--dashboard"])
    assert result.returncode == 0, (
        f"--dashboard returned {result.returncode}\nstderr: {result.stderr[:500]}"
    )


def test_main_check_config_exits_zero():
    """python main.py --check-config must exit with code 0."""
    result = run_command(["main.py", "--check-config"])
    assert result.returncode == 0, (
        f"--check-config returned {result.returncode}\nstderr: {result.stderr[:500]}"
    )


def test_main_device_exits_zero():
    """python main.py --device must exit with code 0."""
    result = run_command(["main.py", "--device"])
    assert result.returncode == 0, (
        f"--device returned {result.returncode}\nstderr: {result.stderr[:500]}"
    )


# ---------------------------------------------------------------------------
# diagnostics module smoke tests
# ---------------------------------------------------------------------------


def test_diagnostics_module_dashboard_exits_zero():
    """python -m src.diagnostics --dashboard must exit with code 0."""
    result = run_command(["-m", "src.diagnostics", "--dashboard"])
    assert result.returncode == 0, (
        f"src.diagnostics --dashboard returned {result.returncode}\n"
        f"stderr: {result.stderr[:500]}"
    )


@pytest.mark.slow
def test_diagnostics_module_health_exits_zero():
    """python -m src.diagnostics --health must exit with code 0 (slow)."""
    result = run_command(["-m", "src.diagnostics", "--health"], timeout=60)
    assert result.returncode == 0, (
        f"src.diagnostics --health returned {result.returncode}\n"
        f"stderr: {result.stderr[:500]}"
    )


# ---------------------------------------------------------------------------
# Output content checks
# ---------------------------------------------------------------------------


def test_status_output_contains_forgemind():
    """--status output must mention ForgeMind Studio."""
    result = run_command(["main.py", "--status"])
    combined = result.stdout + result.stderr
    assert "ForgeMind" in combined, (
        f"'ForgeMind' not found in output:\n{combined[:800]}"
    )


def test_dashboard_output_contains_dashboard():
    """--dashboard output must mention 'Dashboard' or 'Status'."""
    result = run_command(["main.py", "--dashboard"])
    combined = result.stdout + result.stderr
    assert "Dashboard" in combined or "Status" in combined or "ForgeMind" in combined, (
        f"Expected dashboard output, got:\n{combined[:800]}"
    )


# ---------------------------------------------------------------------------
# Error-path smoke tests (Step 26)
# ---------------------------------------------------------------------------


def test_invalid_mode_fails_cleanly():
    """python main.py --mode bad-mode must exit non-zero without raw traceback."""
    result = run_command(["main.py", "--mode", "bad-mode"])
    assert result.returncode != 0, "--mode bad-mode should fail"
    combined = result.stdout + result.stderr
    assert "Traceback" not in combined, (
        f"Raw traceback appeared for --mode bad-mode:\n{combined[:600]}"
    )


def test_conflicting_actions_fail_cleanly():
    """python main.py --dashboard --health-check must exit non-zero without traceback."""
    result = run_command(["main.py", "--dashboard", "--health-check"])
    assert result.returncode != 0, "--dashboard --health-check should fail"
    combined = result.stdout + result.stderr
    assert "Traceback" not in combined, (
        f"Raw traceback appeared for conflicting flags:\n{combined[:600]}"
    )


def test_train_iters_without_mode_train_fails_cleanly():
    """python main.py --train-iters 2 alone must exit non-zero without traceback."""
    result = run_command(["main.py", "--train-iters", "2"])
    assert result.returncode != 0, "--train-iters alone should fail"
    combined = result.stdout + result.stderr
    assert "Traceback" not in combined


def test_debug_mode_with_bad_mode():
    """python main.py --debug --mode bad-mode must still fail cleanly."""
    result = run_command(["main.py", "--debug", "--mode", "bad-mode"])
    assert result.returncode != 0
    combined = result.stdout + result.stderr
    # With --debug, traceback is allowed for the CliUsageError, but the
    # message should still appear somewhere
    assert "bad-mode" in combined or "Invalid mode" in combined or "Traceback" in combined


def test_invalid_flag_returns_nonzero():
    """python main.py --bad-flag should exit non-zero (argparse handles it)."""
    result = run_command(["main.py", "--bad-flag"])
    # argparse exits with 2 for unrecognised arguments
    assert result.returncode != 0


def test_release_prep_exits_zero():
    """python main.py --release-prep must exit with code 0."""
    result = run_command(["main.py", "--release-prep"])
    assert result.returncode == 0, (
        f"--release-prep returned {result.returncode}\nstderr: {result.stderr[:500]}"
    )


def test_release_prep_output_contains_expected_text():
    """--release-prep output must mention Release or Preparation."""
    result = run_command(["main.py", "--release-prep"])
    combined = result.stdout + result.stderr
    assert "Release" in combined or "Preparation" in combined or "ForgeMind" in combined
