"""
ForgeMind Studio — errors.py

Custom exception hierarchy for ForgeMind Studio.

All user-facing errors inherit from ForgeMindError. This lets any part
of the application catch ForgeMindError and display a clean message
to the user instead of exposing a raw Python traceback.
"""


# ---------------------------------------------------------------------------
# Base exception
# ---------------------------------------------------------------------------


class ForgeMindError(Exception):
    """Base exception for all ForgeMind Studio user-facing errors."""


# ---------------------------------------------------------------------------
# Specific exception types
# ---------------------------------------------------------------------------


class ConfigError(ForgeMindError):
    """Raised when a configuration file is missing, unreadable, invalid JSON,
    or contains values that violate required constraints."""


class PathError(ForgeMindError):
    """Raised when a required project directory or file path does not exist
    or cannot be created."""


class DeviceError(ForgeMindError):
    """Raised when hardware / compute-device selection fails unexpectedly
    and no safe fallback is available."""


class ValidationError(ForgeMindError):
    """Raised when user-supplied input or a config value fails a validation
    rule (e.g., out-of-range hyperparameter, incompatible dimensions)."""


class DataPipelineError(ForgeMindError):
    """Raised for data pipeline failures such as corrupt input files,
    failed tokenisation, or shard write errors."""


class ModelShapeError(ForgeMindError):
    """Raised for tensor shape mismatch failures detected during model
    construction or a forward pass."""


class CheckpointError(ForgeMindError):
    """Raised for checkpoint save / load failures."""


class CliUsageError(ForgeMindError):
    """Raised when the user passes invalid CLI arguments, conflicting flags,
    or uses a helper flag without its required parent command."""


class MissingArtifactError(ForgeMindError):
    """Raised when a required project artifact (tokenizer, shard, checkpoint)
    is missing and cannot be found at the expected location."""


class SafeModeError(ForgeMindError):
    """Raised when a command would be unsafe in the current environment,
    e.g., interactive mode in a non-interactive terminal."""


# ---------------------------------------------------------------------------
# Error helpers
# ---------------------------------------------------------------------------


def get_error_title(error: Exception) -> str:
    """Return a friendly title string for a given exception type.

    Args:
        error: Any exception instance.

    Returns:
        str: Human-readable title such as ``"Configuration Error"``.
    """
    title_map = {
        "ConfigError":          "Configuration Error",
        "PathError":            "Path Error",
        "DeviceError":          "Device Error",
        "ValidationError":      "Validation Error",
        "DataPipelineError":    "Data Pipeline Error",
        "ModelShapeError":      "Model Shape Error",
        "CheckpointError":      "Checkpoint Error",
        "CliUsageError":        "CLI Usage Error",
        "MissingArtifactError": "Missing Artifact",
        "SafeModeError":        "Safety Guard",
    }
    return title_map.get(type(error).__name__, "Unexpected Error")


def format_exception_message(error: Exception) -> str:
    """Return a clean, single-line description of an exception.

    Does not include a traceback.

    Args:
        error: Any exception instance.

    Returns:
        str: A human-readable description suitable for a terminal error panel.

    Example:
        >>> format_exception_message(ConfigError("Missing config file"))
        'Missing config file'
    """
    msg = str(error)
    if not msg:
        msg = f"({type(error).__name__})"
    return msg


def get_recovery_hint(error: Exception) -> str | None:
    """Return a helpful next-step hint for common errors.

    Args:
        error: Any exception instance.

    Returns:
        str | None: A recovery suggestion, or ``None`` if no hint applies.
    """
    msg_lower = str(error).lower()
    error_type = type(error).__name__

    if error_type == "CliUsageError":
        return "Run  python main.py --help  to see available commands."

    if error_type == "SafeModeError":
        return "Use  python main.py --generate  for one-shot generation without a terminal."

    if error_type == "MissingArtifactError":
        if "tokenizer" in msg_lower:
            return "Run  python main.py --mode prepare-data  to create the tokenizer."
        if "checkpoint" in msg_lower or ".pt" in msg_lower:
            return "Run  python main.py --mode train --train-iters 2  to create a checkpoint."
        if "shard" in msg_lower or ".bin" in msg_lower or "meta.json" in msg_lower:
            return "Run  python main.py --mode prepare-data  to generate dataset shards."
        return "Run  python main.py --repair-plan  for guided recovery steps."

    if error_type == "ConfigError":
        return "Run  python main.py --health-check  and review config files."

    if error_type == "CheckpointError":
        if "not found" in msg_lower or "missing" in msg_lower:
            return "Run  python main.py --mode train --train-iters 2  first."
        return "Run  python main.py --check-checkpoints  to diagnose."

    if error_type == "DataPipelineError":
        if "tokenizer" in msg_lower or "shard" in msg_lower or ".bin" in msg_lower:
            return "Run  python main.py --mode prepare-data."
        return "Run  python main.py --health-check  to inspect data artifacts."

    if error_type == "ModelShapeError":
        return "Run  python main.py --check-full-model  to verify model health."

    if error_type in ("ValidationError", "PathError"):
        return "Run  python main.py --health-check  and follow repair suggestions."

    return None
