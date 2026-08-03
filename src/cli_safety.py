"""
ForgeMind Studio — cli_safety.py

Phase 7, Step 26: CLI Safety and Argument Conflict Validation.

This module provides lightweight, import-safe CLI guardrails:
  - Mode validation
  - Mutually exclusive action detection
  - Helper flag dependency checks
  - Interactive terminal guard

This module must NOT:
  - Import training modules
  - Import inference modules
  - Run commands
  - Modify files
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from typing import Any

from src.errors import CliUsageError, SafeModeError


# ---------------------------------------------------------------------------
# Dataclass
# ---------------------------------------------------------------------------


@dataclass
class CliSafetyResult:
    """Result of a CLI safety check.

    Attributes:
        command_name:   The flag or command name checked.
        allowed:        Whether the command is safe to proceed.
        message:        Human-readable explanation.
        recommendation: Optional next-step hint.
    """

    command_name: str
    allowed: bool
    message: str
    recommendation: str | None = None


# ---------------------------------------------------------------------------
# Valid modes
# ---------------------------------------------------------------------------

VALID_MODES = {
    "prepare-data",
    "train",
    "sample",
    "diagnostics",
}

# Primary action attributes — only one should be True at a time
_PRIMARY_ACTIONS = [
    "version",
    "status",
    "dashboard",
    "health_check",
    "repair_plan",
    "release_prep",
    "export_diagnostics",
    "run_tests",
    "check_training_setup",
    "check_validation",
    "check_checkpoints",
    "check_inference",
    "check_full_model",
    "check_model",
    "check_attention",
    "check_blocks",
    "check_config",
    "generate",
    "interactive",
    "resume_training",
]


# ---------------------------------------------------------------------------
# Validation functions
# ---------------------------------------------------------------------------


def validate_mode(mode: str | None) -> None:
    """Raise CliUsageError if mode is not valid.

    Args:
        mode: The value of ``--mode`` from argparse, or ``None``.

    Raises:
        CliUsageError: If mode is provided but not in ``VALID_MODES``.
    """
    if mode is None:
        return
    if mode not in VALID_MODES:
        valid = ", ".join(sorted(VALID_MODES))
        raise CliUsageError(
            f"Invalid mode '{mode}'. "
            f"Valid modes are: {valid}.\n"
            "Run  python main.py --help  to see all available commands."
        )


def count_selected_actions(args: Any, action_names: list[str]) -> int:
    """Count how many boolean action flags are True on an argparse namespace.

    Args:
        args:         Argparse namespace.
        action_names: List of attribute names to check.

    Returns:
        int: Number of flags that are True.
    """
    count = 0
    for name in action_names:
        if getattr(args, name, False):
            count += 1
    return count


def validate_mutually_exclusive_actions(args: Any) -> None:
    """Raise CliUsageError if more than one primary action is selected.

    Args:
        args: Argparse namespace.

    Raises:
        CliUsageError: If two or more primary actions are simultaneously True.
    """
    # Build list of active primaries (including --mode if set)
    active: list[str] = []
    for name in _PRIMARY_ACTIONS:
        if getattr(args, name, False):
            active.append(f"--{name.replace('_', '-')}")

    if getattr(args, "mode", None) is not None:
        active.append(f"--mode {args.mode}")

    if len(active) > 1:
        active_str = "  " + "\n  ".join(active)
        raise CliUsageError(
            f"Please run one main action at a time.\n"
            f"You specified:\n{active_str}\n"
            "Run  python main.py --help  to choose one command."
        )


def validate_flag_dependencies(args: Any) -> None:
    """Raise CliUsageError if a helper flag is used without its parent command.

    Args:
        args: Argparse namespace.

    Raises:
        CliUsageError: If dependency is violated.
    """
    # --train-iters is only valid with --mode train or --resume-training
    train_iters = getattr(args, "train_iters", None)
    if train_iters is not None:
        mode_is_train   = getattr(args, "mode", None) == "train"
        is_resume       = getattr(args, "resume_training", False)
        if not mode_is_train and not is_resume:
            raise CliUsageError(
                "--train-iters is only valid when used with "
                "--mode train or --resume-training.\n"
                "Example:  python main.py --mode train --train-iters 2"
            )

    # --smoke-tests and --test-verbose only make sense with --run-tests
    if getattr(args, "smoke_tests", False) and not getattr(args, "run_tests", False):
        raise CliUsageError(
            "--smoke-tests is only valid when used with --run-tests.\n"
            "Example:  python main.py --run-tests --smoke-tests"
        )
    if getattr(args, "test_verbose", False) and not getattr(args, "run_tests", False):
        raise CliUsageError(
            "--test-verbose is only valid when used with --run-tests.\n"
            "Example:  python main.py --run-tests --test-verbose"
        )


def is_interactive_terminal() -> bool:
    """Return whether stdin appears to be an interactive terminal.

    Returns:
        bool: ``True`` if stdin is a TTY (i.e. a real terminal).
    """
    return bool(getattr(sys.stdin, "isatty", lambda: False)())


def ensure_interactive_allowed() -> None:
    """Raise SafeModeError if interactive mode cannot work in this environment.

    Raises:
        SafeModeError: If stdin is not an interactive terminal.
    """
    if not is_interactive_terminal():
        raise SafeModeError(
            "Interactive mode requires a real interactive terminal.\n"
            "stdin does not appear to be a TTY in the current environment."
        )


def validate_cli_args(args: Any) -> None:
    """Run all CLI safety checks before command routing.

    Args:
        args: Argparse namespace from ``build_parser().parse_args()``.

    Raises:
        CliUsageError: On any CLI validation failure.
    """
    validate_mode(getattr(args, "mode", None))
    validate_mutually_exclusive_actions(args)
    validate_flag_dependencies(args)
