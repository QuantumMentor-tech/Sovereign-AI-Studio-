"""
ForgeMind Studio — tests/test_error_hardening.py

Tests for error class hierarchy and helper functions added in Step 26.
"""

from __future__ import annotations

import pytest

from src.errors import (
    CliUsageError,
    ConfigError,
    CheckpointError,
    DataPipelineError,
    ForgeMindError,
    MissingArtifactError,
    ModelShapeError,
    PathError,
    SafeModeError,
    ValidationError,
    format_exception_message,
    get_error_title,
    get_recovery_hint,
)


# ---------------------------------------------------------------------------
# Error hierarchy
# ---------------------------------------------------------------------------


def test_all_errors_inherit_from_forgemind_error():
    """All custom errors must inherit from ForgeMindError."""
    for cls in (ConfigError, PathError, ValidationError, DataPipelineError,
                ModelShapeError, CheckpointError, CliUsageError,
                MissingArtifactError, SafeModeError):
        assert issubclass(cls, ForgeMindError), f"{cls.__name__} does not inherit ForgeMindError"


def test_error_classes_are_distinct():
    """Each error class must be a distinct type."""
    classes = [ConfigError, PathError, ValidationError, DataPipelineError,
               ModelShapeError, CheckpointError, CliUsageError,
               MissingArtifactError, SafeModeError]
    assert len(set(classes)) == len(classes)


# ---------------------------------------------------------------------------
# get_error_title tests
# ---------------------------------------------------------------------------


def test_get_error_title_known_types():
    """get_error_title returns a non-empty string for all known error types."""
    test_cases = [
        (ConfigError("x"),          "Configuration Error"),
        (PathError("x"),            "Path Error"),
        (ValidationError("x"),      "Validation Error"),
        (DataPipelineError("x"),    "Data Pipeline Error"),
        (ModelShapeError("x"),      "Model Shape Error"),
        (CheckpointError("x"),      "Checkpoint Error"),
        (CliUsageError("x"),        "CLI Usage Error"),
        (MissingArtifactError("x"), "Missing Artifact"),
        (SafeModeError("x"),        "Safety Guard"),
    ]
    for exc, expected_title in test_cases:
        result = get_error_title(exc)
        assert result == expected_title, (
            f"For {type(exc).__name__}: expected {expected_title!r}, got {result!r}"
        )


def test_get_error_title_unknown_error():
    """get_error_title returns 'Unexpected Error' for unknown types."""
    class WeirdError(Exception):
        pass
    result = get_error_title(WeirdError("oops"))
    assert result == "Unexpected Error"


# ---------------------------------------------------------------------------
# format_exception_message tests
# ---------------------------------------------------------------------------


def test_format_exception_message_returns_string():
    """format_exception_message returns a non-empty string."""
    exc = ValidationError("bad config value")
    result = format_exception_message(exc)
    assert isinstance(result, str)
    assert "bad config value" in result


def test_format_exception_message_no_traceback():
    """format_exception_message does not include 'Traceback'."""
    exc = ConfigError("missing field vocab_size")
    result = format_exception_message(exc)
    assert "Traceback" not in result
    assert "traceback" not in result.lower()


def test_format_exception_message_empty_error():
    """format_exception_message handles empty error message gracefully."""
    exc = ValidationError("")
    result = format_exception_message(exc)
    assert isinstance(result, str)


# ---------------------------------------------------------------------------
# get_recovery_hint tests
# ---------------------------------------------------------------------------


def test_recovery_hint_missing_tokenizer():
    """MissingArtifactError mentioning tokenizer → prepare-data hint."""
    exc = MissingArtifactError("Tokenizer file not found: data/processed/tokenizer.json")
    hint = get_recovery_hint(exc)
    assert hint is not None
    assert "prepare-data" in hint


def test_recovery_hint_missing_checkpoint():
    """MissingArtifactError mentioning checkpoint → train hint."""
    exc = MissingArtifactError("Checkpoint file not found: checkpoints/latest.pt")
    hint = get_recovery_hint(exc)
    assert hint is not None
    assert "train" in hint


def test_recovery_hint_cli_usage():
    """CliUsageError → --help hint."""
    exc = CliUsageError("Too many flags")
    hint = get_recovery_hint(exc)
    assert hint is not None
    assert "--help" in hint


def test_recovery_hint_safe_mode():
    """SafeModeError → one-shot generation hint."""
    exc = SafeModeError("Not a TTY")
    hint = get_recovery_hint(exc)
    assert hint is not None
    assert "generate" in hint.lower()


def test_recovery_hint_config_error():
    """ConfigError → health-check hint."""
    exc = ConfigError("Missing field")
    hint = get_recovery_hint(exc)
    assert hint is not None
    assert "health-check" in hint


def test_recovery_hint_unknown_returns_none_or_string():
    """get_recovery_hint returns None or a string for unknown types."""
    exc = RuntimeError("unknown error")
    hint = get_recovery_hint(exc)
    assert hint is None or isinstance(hint, str)


# ---------------------------------------------------------------------------
# print_clean_exception tests (via capsys)
# ---------------------------------------------------------------------------


def test_print_clean_exception_no_traceback_by_default(capsys):
    """print_clean_exception without debug must not print 'Traceback'."""
    try:
        from main import print_clean_exception
    except ImportError:
        pytest.skip("print_clean_exception not importable from main")

    exc = ValidationError("test error for hardening")
    print_clean_exception(exc, debug=False)

    captured = capsys.readouterr()
    combined = captured.out + captured.err
    assert "Traceback" not in combined, (
        "Raw traceback appeared in non-debug mode"
    )


def test_print_clean_exception_message_appears(capsys):
    """print_clean_exception must output the error message in some form."""
    try:
        from main import print_clean_exception
    except ImportError:
        pytest.skip("print_clean_exception not importable from main")

    exc = CliUsageError("please run one action at a time")
    print_clean_exception(exc, debug=False)

    captured = capsys.readouterr()
    combined = captured.out + captured.err
    # The error message should appear somewhere in the output
    assert "one action" in combined or "CLI" in combined or "action" in combined
