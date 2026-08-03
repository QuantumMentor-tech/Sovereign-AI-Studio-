"""
ForgeMind Studio — tests/test_cli_safety.py

Tests for src.cli_safety — pure logic, no CLI commands executed.
"""

from __future__ import annotations

import types
from unittest.mock import patch

import pytest

from src.cli_safety import (
    CliSafetyResult,
    VALID_MODES,
    count_selected_actions,
    ensure_interactive_allowed,
    is_interactive_terminal,
    validate_cli_args,
    validate_flag_dependencies,
    validate_mode,
    validate_mutually_exclusive_actions,
)
from src.errors import CliUsageError, SafeModeError


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _ns(**kwargs):
    """Create a simple namespace for testing."""
    ns = types.SimpleNamespace(
        version=False, status=False, dashboard=False,
        health_check=False, repair_plan=False, export_diagnostics=False,
        run_tests=False, check_training_setup=False, check_validation=False,
        check_checkpoints=False, check_inference=False, check_full_model=False,
        check_model=False, check_attention=False, check_blocks=False,
        check_config=False, generate=False, interactive=False,
        resume_training=False, mode=None, train_iters=None,
        smoke_tests=False, test_verbose=False,
    )
    for k, v in kwargs.items():
        setattr(ns, k, v)
    return ns


# ---------------------------------------------------------------------------
# Mode validation tests
# ---------------------------------------------------------------------------


def test_validate_mode_accepts_none():
    """validate_mode(None) must not raise."""
    validate_mode(None)


def test_validate_mode_accepts_valid_modes():
    """validate_mode accepts each valid mode."""
    for mode in VALID_MODES:
        validate_mode(mode)


def test_validate_mode_rejects_bad_mode():
    """validate_mode raises CliUsageError for unknown modes."""
    with pytest.raises(CliUsageError):
        validate_mode("bad-mode")


def test_validate_mode_rejects_empty_string():
    """validate_mode raises CliUsageError for an empty string."""
    with pytest.raises(CliUsageError):
        validate_mode("")


# ---------------------------------------------------------------------------
# count_selected_actions tests
# ---------------------------------------------------------------------------


def test_count_selected_actions_zero():
    """No flags set → count is 0."""
    ns = _ns()
    assert count_selected_actions(ns, ["dashboard", "health_check"]) == 0


def test_count_selected_actions_one():
    """One flag set → count is 1."""
    ns = _ns(dashboard=True)
    assert count_selected_actions(ns, ["dashboard", "health_check"]) == 1


def test_count_selected_actions_two():
    """Two flags set → count is 2."""
    ns = _ns(dashboard=True, health_check=True)
    assert count_selected_actions(ns, ["dashboard", "health_check"]) == 2


# ---------------------------------------------------------------------------
# Mutually exclusive action tests
# ---------------------------------------------------------------------------


def test_validate_mutually_exclusive_single_action_ok():
    """Single primary action does not raise."""
    ns = _ns(dashboard=True)
    validate_mutually_exclusive_actions(ns)  # must not raise


def test_validate_mutually_exclusive_two_actions_raises():
    """Two primary actions together raise CliUsageError."""
    ns = _ns(dashboard=True, health_check=True)
    with pytest.raises(CliUsageError):
        validate_mutually_exclusive_actions(ns)


def test_validate_mutually_exclusive_mode_and_flag_raises():
    """A primary flag combined with --mode raises CliUsageError."""
    ns = _ns(dashboard=True, mode="train")
    with pytest.raises(CliUsageError):
        validate_mutually_exclusive_actions(ns)


# ---------------------------------------------------------------------------
# Flag dependency tests
# ---------------------------------------------------------------------------


def test_validate_flag_dependencies_train_iters_with_mode_train_ok():
    """--train-iters with --mode train must not raise."""
    ns = _ns(mode="train", train_iters=2)
    validate_flag_dependencies(ns)


def test_validate_flag_dependencies_train_iters_with_resume_ok():
    """--train-iters with --resume-training must not raise."""
    ns = _ns(resume_training=True, train_iters=4)
    validate_flag_dependencies(ns)


def test_validate_flag_dependencies_train_iters_alone_raises():
    """--train-iters alone (no --mode train or --resume) raises CliUsageError."""
    ns = _ns(train_iters=2)
    with pytest.raises(CliUsageError):
        validate_flag_dependencies(ns)


def test_validate_flag_dependencies_smoke_tests_without_run_tests_raises():
    """--smoke-tests without --run-tests raises CliUsageError."""
    ns = _ns(smoke_tests=True)
    with pytest.raises(CliUsageError):
        validate_flag_dependencies(ns)


def test_validate_flag_dependencies_smoke_tests_with_run_tests_ok():
    """--smoke-tests with --run-tests must not raise."""
    ns = _ns(run_tests=True, smoke_tests=True)
    validate_flag_dependencies(ns)


# ---------------------------------------------------------------------------
# Terminal guard tests
# ---------------------------------------------------------------------------


def test_ensure_interactive_allowed_blocks_non_tty(monkeypatch):
    """ensure_interactive_allowed raises SafeModeError when stdin is not a TTY."""
    monkeypatch.setattr("sys.stdin", type("FakeStdin", (), {"isatty": lambda self: False})())
    with pytest.raises(SafeModeError):
        ensure_interactive_allowed()


def test_is_interactive_terminal_returns_bool():
    """is_interactive_terminal always returns a bool."""
    result = is_interactive_terminal()
    assert isinstance(result, bool)


# ---------------------------------------------------------------------------
# CliSafetyResult dataclass
# ---------------------------------------------------------------------------


def test_cli_safety_result_fields():
    """CliSafetyResult stores its fields correctly."""
    r = CliSafetyResult(
        command_name="--dashboard",
        allowed=True,
        message="OK",
        recommendation=None,
    )
    assert r.command_name == "--dashboard"
    assert r.allowed is True
    assert r.recommendation is None


# ---------------------------------------------------------------------------
# Release prep conflict tests (Step 27)
# ---------------------------------------------------------------------------


def test_validate_mutually_exclusive_dashboard_and_release_prep_raises():
    """--dashboard and --release-prep together must raise CliUsageError."""
    ns = _ns(dashboard=True, release_prep=True)
    with pytest.raises(CliUsageError):
        validate_mutually_exclusive_actions(ns)


def test_validate_release_prep_alone_ok():
    """--release-prep alone must not raise."""
    ns = _ns(release_prep=True)
    validate_mutually_exclusive_actions(ns)  # must not raise
