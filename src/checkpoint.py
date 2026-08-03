"""
ForgeMind Studio — checkpoint.py

Phase 4, Step 16: Checkpoint Saving and Resume.

This module manages all checkpoint operations for NanoText-Core:
  - Checkpoint config validation.
  - Path resolution (always relative to project root).
  - Building the full checkpoint payload (model + optimizer + metadata).
  - Saving latest and best .pt checkpoints.
  - Optional model-only safetensors export.
  - Loading and validating checkpoint payloads.
  - Resume training from a saved checkpoint.
  - Checkpoint readiness check command.

What this module does NOT do:
  - Inference / text generation    — Phase 5
  - Autoregressive sampling        — Phase 5
  - Checkpoint diff or comparison  — future

Run directly:
    python -m src.checkpoint
"""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config_loader import load_train_config
from src.console import (
    print_config_table,
    print_error,
    print_info,
    print_success,
    print_warning,
    safe_print_step,
)
from src.errors import CheckpointError, ValidationError
from src.paths import PROJECT_ROOT

# ---------------------------------------------------------------------------
# Safe PyTorch import
# ---------------------------------------------------------------------------

try:
    import torch
except ImportError:
    torch = None  # type: ignore[assignment]

# ---------------------------------------------------------------------------
# Safe safetensors import
# ---------------------------------------------------------------------------

try:
    from safetensors.torch import save_file as save_safetensors_file  # type: ignore[import]
except ImportError:
    save_safetensors_file = None  # type: ignore[assignment]


# ---------------------------------------------------------------------------
# Dataclasses
# ---------------------------------------------------------------------------


@dataclass
class CheckpointPaths:
    """Project-relative paths for all checkpoint files.

    All fields are relative POSIX path strings — never absolute.

    Attributes:
        checkpoint_dir:     Directory that holds checkpoint files.
        latest_pt:          Full resume checkpoint (latest iteration).
        best_pt:            Full resume checkpoint (best validation loss).
        latest_safetensors: Model-only safetensors export (latest), or None.
        best_safetensors:   Model-only safetensors export (best), or None.
        resume_path:        Path used when resuming training.
    """

    checkpoint_dir: str
    latest_pt: str
    best_pt: str
    latest_safetensors: str | None
    best_safetensors: str | None
    resume_path: str


@dataclass
class CheckpointSaveResult:
    """Structured result from one checkpoint save operation.

    Attributes:
        checkpoint_type:  ``"latest"`` or ``"best"``.
        pt_path:          Relative path to the saved ``.pt`` file.
        safetensors_path: Relative path to saved safetensors file, or None.
        iteration:        Training iteration at which checkpoint was saved.
        train_loss:       Training loss at save time (may be None).
        val_loss:         Validation loss at save time (may be None).
        best_val_loss:    Best validation loss seen (may be None).
        tokens_seen:      Cumulative tokens processed at save time.
        saved_at:         UTC ISO timestamp string.
    """

    checkpoint_type: str
    pt_path: str
    safetensors_path: str | None
    iteration: int
    train_loss: float | None
    val_loss: float | None
    best_val_loss: float | None
    tokens_seen: int
    saved_at: str


@dataclass
class CheckpointLoadResult:
    """Structured result from one checkpoint load/resume operation.

    Attributes:
        checkpoint_path: Relative path to the loaded checkpoint file.
        iteration:       Iteration stored inside the checkpoint.
        next_iteration:  First iteration to run after resume.
        train_loss:      Training loss recorded in the checkpoint.
        val_loss:        Validation loss recorded in the checkpoint.
        best_val_loss:   Best validation loss recorded in the checkpoint.
        tokens_seen:     Cumulative tokens recorded in the checkpoint.
        loaded_at:       UTC ISO timestamp of when the load occurred.
    """

    checkpoint_path: str
    iteration: int
    next_iteration: int
    train_loss: float | None
    val_loss: float | None
    best_val_loss: float | None
    tokens_seen: int
    loaded_at: str


# ---------------------------------------------------------------------------
# Torch availability guard
# ---------------------------------------------------------------------------


def ensure_torch_available() -> None:
    """Raise a clean error if PyTorch is not installed.

    Raises:
        CheckpointError: If ``torch`` could not be imported.
    """
    if torch is None:
        raise CheckpointError(
            "PyTorch is required for checkpoint saving and loading. "
            "Install dependencies with:  pip install -r requirements.txt"
        )


# ---------------------------------------------------------------------------
# Path helpers
# ---------------------------------------------------------------------------


def make_relative_path(path: Path) -> str:
    """Return a POSIX-style relative path string anchored at PROJECT_ROOT.

    Args:
        path: Absolute or relative ``Path`` object.

    Returns:
        str: Relative POSIX path string, or ``str(path)`` as fallback.
    """
    try:
        return path.relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return str(path)


def resolve_project_path(relative_path: str | Path) -> Path:
    """Resolve a relative path under the project root.

    Args:
        relative_path: A relative path string or ``Path``.

    Returns:
        Path: Resolved absolute path under ``PROJECT_ROOT``.

    Raises:
        CheckpointError: If the path is absolute (not portable).
    """
    p = Path(relative_path)
    if p.is_absolute():
        raise CheckpointError(
            f"Absolute paths are not allowed in checkpoint config. Found: {p}\n"
            "Use a relative path such as 'checkpoints/latest.pt'."
        )
    return (PROJECT_ROOT / p).resolve()


# ---------------------------------------------------------------------------
# Checkpoint config validation
# ---------------------------------------------------------------------------


def validate_checkpoint_config(train_config: dict[str, Any]) -> None:
    """Validate all checkpoint-related fields in ``config/train_config.json``.

    Required fields:
      - ``checkpoint_dir``                  — relative directory path
      - ``latest_checkpoint_path``          — relative ``.pt`` path
      - ``best_checkpoint_path``            — relative ``.pt`` path
      - ``save_safetensors_if_available``   — bool
      - ``resume_from_checkpoint``          — bool
      - ``resume_checkpoint_path``          — relative ``.pt`` path

    Optional fields (validated if present):
      - ``latest_safetensors_path``         — relative ``.safetensors`` path
      - ``best_safetensors_path``           — relative ``.safetensors`` path

    Args:
        train_config: Loaded training config dictionary.

    Raises:
        CheckpointError: If any field is missing or invalid.
    """
    # Required string paths
    required_paths = {
        "checkpoint_dir": None,
        "latest_checkpoint_path": ".pt",
        "best_checkpoint_path": ".pt",
        "resume_checkpoint_path": ".pt",
    }
    for key, suffix in required_paths.items():
        val = train_config.get(key)
        if val is None:
            raise CheckpointError(
                f"train_config.json: required checkpoint field '{key}' is missing."
            )
        if not isinstance(val, str) or not val:
            raise CheckpointError(
                f"Invalid train_config.{key}: expected non-empty relative string."
            )
        if Path(val).is_absolute():
            raise CheckpointError(
                f"Invalid train_config.{key}: must be a relative path, got '{val}'."
            )
        if suffix and not val.endswith(suffix):
            raise CheckpointError(
                f"Invalid train_config.{key}: expected relative {suffix} path, got '{val}'."
            )

    # Required booleans
    for key in ("save_safetensors_if_available", "resume_from_checkpoint"):
        val = train_config.get(key)
        if val is None:
            raise CheckpointError(
                f"train_config.json: required checkpoint field '{key}' is missing."
            )
        if not isinstance(val, bool):
            raise CheckpointError(
                f"Invalid train_config.{key}: expected bool, got {val!r}."
            )

    # Optional safetensors paths
    for key in ("latest_safetensors_path", "best_safetensors_path"):
        val = train_config.get(key)
        if val is not None:
            if not isinstance(val, str) or not val:
                raise CheckpointError(
                    f"Invalid train_config.{key}: expected non-empty relative string."
                )
            if Path(val).is_absolute():
                raise CheckpointError(
                    f"Invalid train_config.{key}: must be a relative path, got '{val}'."
                )
            if not val.endswith(".safetensors"):
                raise CheckpointError(
                    f"Invalid train_config.{key}: expected relative .safetensors path."
                )


# ---------------------------------------------------------------------------
# Checkpoint path resolver
# ---------------------------------------------------------------------------


def get_checkpoint_paths(
    train_config: dict[str, Any] | None = None,
) -> CheckpointPaths:
    """Resolve and return all checkpoint file paths.

    Creates the checkpoint directory if it does not exist.

    Args:
        train_config: Optional pre-loaded config.  Loaded automatically
                      if not provided.

    Returns:
        CheckpointPaths: All checkpoint paths as relative POSIX strings.

    Raises:
        CheckpointError: If config is invalid.
    """
    if train_config is None:
        train_config = load_train_config()

    validate_checkpoint_config(train_config)

    # Ensure checkpoint directory exists
    ckpt_dir = resolve_project_path(train_config["checkpoint_dir"])
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    # Safetensors paths — use config if present, otherwise derive defaults
    latest_st = train_config.get(
        "latest_safetensors_path", "checkpoints/latest.safetensors"
    )
    best_st = train_config.get(
        "best_safetensors_path", "checkpoints/best.safetensors"
    )

    return CheckpointPaths(
        checkpoint_dir      = train_config["checkpoint_dir"],
        latest_pt           = train_config["latest_checkpoint_path"],
        best_pt             = train_config["best_checkpoint_path"],
        latest_safetensors  = latest_st,
        best_safetensors    = best_st,
        resume_path         = train_config["resume_checkpoint_path"],
    )


# ---------------------------------------------------------------------------
# Model unwrapper
# ---------------------------------------------------------------------------


def unwrap_model_for_state_dict(model):
    """Return the underlying model, unwrapping torch.compile if needed.

    When a model is compiled via ``torch.compile``, it may store the
    original module in ``model._orig_mod``.  Saving the compiled wrapper's
    state dict directly can cause issues on load.

    Args:
        model: Possibly compiled ``LocalForgeSLM``.

    Returns:
        The raw (unwrapped) model.
    """
    if hasattr(model, "_orig_mod"):
        return model._orig_mod
    return model


# ---------------------------------------------------------------------------
# Checkpoint payload builder
# ---------------------------------------------------------------------------


def build_checkpoint_payload(
    *,
    model,
    optimizer,
    train_config: dict[str, Any],
    model_config: dict[str, Any],
    iteration: int,
    train_loss: float | None,
    val_loss: float | None,
    best_val_loss: float | None,
    tokens_seen: int,
    scaler=None,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build the full checkpoint payload dictionary.

    Contains model weights, optimizer state, scaler state, training
    metadata, config snapshots, and housekeeping fields.

    Does NOT include raw batches, logits, dataset text, or API keys.

    Args:
        model:        ``LocalForgeSLM`` (may be compiled).
        optimizer:    ``torch.optim.AdamW`` instance.
        train_config: Training config dict (snapshot only — no live objects).
        model_config: Model config dict (snapshot only).
        iteration:    Current training iteration.
        train_loss:   Training loss at this iteration.
        val_loss:     Validation loss at this iteration.
        best_val_loss: Best validation loss seen so far.
        tokens_seen:  Cumulative token count.
        scaler:       Optional ``GradScaler`` instance.
        extra:        Optional extra metadata dict.

    Returns:
        dict: Full checkpoint payload (save with ``torch.save``).

    Raises:
        CheckpointError: If PyTorch is not available.
    """
    ensure_torch_available()

    model_to_save = unwrap_model_for_state_dict(model)

    return {
        "project_name":          "ForgeMind Studio",
        "engine_name":           "NanoText-Core",
        "checkpoint_version":    1,
        "created_at":            datetime.now(tz=timezone.utc).isoformat(),
        "iteration":             iteration,
        "next_iteration":        iteration + 1,
        "train_loss":            train_loss,
        "val_loss":              val_loss,
        "best_val_loss":         best_val_loss,
        "tokens_seen":           tokens_seen,
        "model_state_dict":      model_to_save.state_dict(),
        "optimizer_state_dict":  optimizer.state_dict(),
        "scaler_state_dict":     scaler.state_dict() if scaler is not None else None,
        "train_config":          train_config,
        "model_config":          model_config,
        "extra":                 extra or {},
    }


# ---------------------------------------------------------------------------
# .pt saver
# ---------------------------------------------------------------------------


def save_pt_checkpoint(payload: dict[str, Any], path: Path) -> None:
    """Save a full checkpoint payload to a ``.pt`` file.

    Args:
        payload: Dict built by :func:`build_checkpoint_payload`.
        path:    Absolute destination path.

    Raises:
        CheckpointError: If PyTorch is unavailable or the save fails.
    """
    ensure_torch_available()

    path.parent.mkdir(parents=True, exist_ok=True)

    try:
        torch.save(payload, path)
    except Exception as exc:
        raise CheckpointError(
            f"Failed to save checkpoint to '{make_relative_path(path)}': {exc}"
        ) from exc

    if not path.exists() or path.stat().st_size == 0:
        raise CheckpointError(
            f"Checkpoint file appears empty or missing after save: "
            f"'{make_relative_path(path)}'"
        )


# ---------------------------------------------------------------------------
# safetensors model-only saver
# ---------------------------------------------------------------------------


def save_model_safetensors(model, path: Path) -> bool:
    """Export model weights to a safetensors file (model-only).

    This is a supplementary export only.  It cannot replace ``.pt``
    checkpoints for resume because it does not contain optimizer state.

    Args:
        model: ``LocalForgeSLM`` (may be compiled).
        path:  Absolute destination path.

    Returns:
        bool: ``True`` if saved, ``False`` if skipped or failed.
    """
    if save_safetensors_file is None:
        print_warning(
            "safetensors is not available. Skipping safetensors export. "
            "Install with:  pip install safetensors"
        )
        return False

    model_to_save = unwrap_model_for_state_dict(model)
    path.parent.mkdir(parents=True, exist_ok=True)

    try:
        save_safetensors_file(model_to_save.state_dict(), str(path))
    except Exception as exc:  # noqa: BLE001
        print_warning(
            f"safetensors export failed ({type(exc).__name__}: {exc}). "
            f"The .pt checkpoint was saved successfully and can still be used for resume."
        )
        return False

    if not path.exists() or path.stat().st_size == 0:
        print_warning(
            f"safetensors file appears empty after export: '{make_relative_path(path)}'"
        )
        return False

    return True


# ---------------------------------------------------------------------------
# Full training checkpoint saver
# ---------------------------------------------------------------------------


def save_training_checkpoint(
    *,
    checkpoint_type: str,
    model,
    optimizer,
    train_config: dict[str, Any],
    model_config: dict[str, Any],
    iteration: int,
    train_loss: float | None,
    val_loss: float | None,
    best_val_loss: float | None,
    tokens_seen: int,
    scaler=None,
    extra: dict[str, Any] | None = None,
) -> CheckpointSaveResult:
    """Save a full training checkpoint (and optionally a safetensors export).

    Args:
        checkpoint_type: ``"latest"`` or ``"best"``.
        model:           ``LocalForgeSLM`` instance.
        optimizer:       ``torch.optim.AdamW`` instance.
        train_config:    Training config dictionary.
        model_config:    Model config dictionary.
        iteration:       Current training iteration.
        train_loss:      Training loss at this point.
        val_loss:        Validation loss at this point.
        best_val_loss:   Best validation loss seen.
        tokens_seen:     Cumulative tokens processed.
        scaler:          Optional ``GradScaler``.
        extra:           Optional extra metadata.

    Returns:
        CheckpointSaveResult: Details of what was saved.

    Raises:
        CheckpointError: If checkpoint_type is unknown or saving fails.
    """
    if checkpoint_type not in ("latest", "best"):
        raise CheckpointError(
            f"Unknown checkpoint_type '{checkpoint_type}'. "
            "Must be 'latest' or 'best'."
        )

    paths = get_checkpoint_paths(train_config)
    saved_at = datetime.now(tz=timezone.utc).isoformat()

    # Choose target paths
    if checkpoint_type == "latest":
        pt_path_rel   = paths.latest_pt
        st_path_rel   = paths.latest_safetensors
    else:
        pt_path_rel   = paths.best_pt
        st_path_rel   = paths.best_safetensors

    pt_path = resolve_project_path(pt_path_rel)

    # Build and save .pt payload
    payload = build_checkpoint_payload(
        model         = model,
        optimizer     = optimizer,
        train_config  = train_config,
        model_config  = model_config,
        iteration     = iteration,
        train_loss    = train_loss,
        val_loss      = val_loss,
        best_val_loss = best_val_loss,
        tokens_seen   = tokens_seen,
        scaler        = scaler,
        extra         = extra,
    )
    save_pt_checkpoint(payload, pt_path)

    # Optional safetensors export
    st_saved_path: str | None = None
    if bool(train_config.get("save_safetensors_if_available", False)) and st_path_rel:
        st_path = resolve_project_path(st_path_rel)
        saved_ok = save_model_safetensors(model, st_path)
        if saved_ok:
            st_saved_path = st_path_rel

    # Print summary table
    print_config_table(
        f"{'Latest' if checkpoint_type == 'latest' else 'Best'} Checkpoint Saved",
        {
            "type":          checkpoint_type,
            "pt_path":       pt_path_rel,
            "safetensors":   st_saved_path or "skipped",
            "iteration":     iteration,
            "train_loss":    f"{train_loss:.4f}" if train_loss is not None else "N/A",
            "val_loss":      f"{val_loss:.4f}" if val_loss is not None else "N/A",
            "best_val_loss": f"{best_val_loss:.4f}" if best_val_loss is not None else "N/A",
            "tokens_seen":   f"{tokens_seen:,}",
        },
    )

    label = "Latest checkpoint saved." if checkpoint_type == "latest" else "Best checkpoint saved."
    print_success(label)

    return CheckpointSaveResult(
        checkpoint_type = checkpoint_type,
        pt_path         = pt_path_rel,
        safetensors_path = st_saved_path,
        iteration       = iteration,
        train_loss      = train_loss,
        val_loss        = val_loss,
        best_val_loss   = best_val_loss,
        tokens_seen     = tokens_seen,
        saved_at        = saved_at,
    )


# ---------------------------------------------------------------------------
# Checkpoint payload validator
# ---------------------------------------------------------------------------


def validate_checkpoint_payload(payload: dict[str, Any]) -> None:
    """Validate that a loaded checkpoint payload has all required fields.

    Args:
        payload: Dictionary loaded from a ``.pt`` file.

    Raises:
        CheckpointError: If any required field is missing or invalid.
    """
    if not isinstance(payload, dict):
        raise CheckpointError(
            f"Checkpoint payload must be a dict, got {type(payload).__name__}."
        )

    required = [
        "checkpoint_version", "iteration", "next_iteration",
        "model_state_dict", "optimizer_state_dict",
        "train_config", "model_config", "tokens_seen",
    ]
    for key in required:
        if key not in payload:
            raise CheckpointError(
                f"Checkpoint payload is missing required field '{key}'. "
                "The checkpoint may be corrupt or incompatible."
            )

    if not isinstance(payload["checkpoint_version"], int):
        raise CheckpointError(
            "Checkpoint field 'checkpoint_version' must be an integer."
        )

    iteration = payload["iteration"]
    if not isinstance(iteration, int) or iteration < 0:
        raise CheckpointError(
            f"Checkpoint field 'iteration' must be a non-negative integer, "
            f"got {iteration!r}."
        )

    next_iter = payload["next_iteration"]
    if next_iter != iteration + 1:
        raise CheckpointError(
            f"Checkpoint field 'next_iteration' ({next_iter}) must equal "
            f"iteration + 1 ({iteration + 1})."
        )

    if not isinstance(payload["train_config"], dict):
        raise CheckpointError("Checkpoint field 'train_config' must be a dict.")

    if not isinstance(payload["model_config"], dict):
        raise CheckpointError("Checkpoint field 'model_config' must be a dict.")

    tokens = payload["tokens_seen"]
    if not isinstance(tokens, int) or tokens < 0:
        raise CheckpointError(
            f"Checkpoint field 'tokens_seen' must be a non-negative integer, "
            f"got {tokens!r}."
        )


# ---------------------------------------------------------------------------
# Checkpoint payload loader
# ---------------------------------------------------------------------------


def load_checkpoint_payload(
    path: str | Path,
    map_location: str = "cpu",
) -> dict[str, Any]:
    """Load and validate a checkpoint from a ``.pt`` file.

    Args:
        path:         Path to the ``.pt`` file.
        map_location: Device string for ``torch.load`` (default ``"cpu"``).

    Returns:
        dict: Validated checkpoint payload.

    Raises:
        CheckpointError: If PyTorch is unavailable, file is missing, or
                         payload validation fails.
    """
    ensure_torch_available()

    resolved = resolve_project_path(path)

    if not resolved.exists():
        raise CheckpointError(
            f"Checkpoint not found: '{make_relative_path(resolved)}'\n"
            "Train first or disable resume_from_checkpoint in "
            "config/train_config.json."
        )
    if not resolved.is_file():
        raise CheckpointError(
            f"Expected a file at '{make_relative_path(resolved)}', "
            "but found a directory."
        )

    try:
        payload = torch.load(resolved, map_location=map_location)
    except Exception as exc:
        raise CheckpointError(
            f"Failed to load checkpoint '{make_relative_path(resolved)}': {exc}"
        ) from exc

    validate_checkpoint_payload(payload)
    return payload


# ---------------------------------------------------------------------------
# Full training state loader
# ---------------------------------------------------------------------------


def load_training_checkpoint(
    *,
    model,
    optimizer,
    checkpoint_path: str | Path,
    device: str,
    scaler=None,
) -> CheckpointLoadResult:
    """Load a checkpoint and restore model, optimizer, and scaler state.

    Args:
        model:            ``LocalForgeSLM`` instance.
        optimizer:        ``torch.optim.AdamW`` instance.
        checkpoint_path:  Relative path to the ``.pt`` file.
        device:           Device string for tensor placement.
        scaler:           Optional ``GradScaler`` to restore.

    Returns:
        CheckpointLoadResult: Resume metadata.

    Raises:
        CheckpointError: On any load or restore failure.
    """
    ensure_torch_available()

    # Load payload — always load to CPU first, then move tensors to device
    payload = load_checkpoint_payload(checkpoint_path, map_location="cpu")

    model_to_load = unwrap_model_for_state_dict(model)

    # Restore model weights
    try:
        model_to_load.load_state_dict(payload["model_state_dict"])
    except Exception as exc:
        raise CheckpointError(
            f"Failed to restore model weights from checkpoint: {exc}\n"
            "The model architecture may have changed since the checkpoint was saved."
        ) from exc

    # Move model to target device
    model_to_load.to(device)

    # Restore optimizer state
    try:
        optimizer.load_state_dict(payload["optimizer_state_dict"])
    except Exception as exc:
        raise CheckpointError(
            f"Failed to restore optimizer state from checkpoint: {exc}\n"
            "The model config or architecture may have changed."
        ) from exc

    # Move optimizer tensors to device
    for state in optimizer.state.values():
        for k, v in state.items():
            if torch.is_tensor(v):
                state[k] = v.to(device)

    # Restore scaler state if applicable
    if scaler is not None and payload.get("scaler_state_dict") is not None:
        try:
            scaler.load_state_dict(payload["scaler_state_dict"])
        except Exception as exc:  # noqa: BLE001
            print_warning(
                f"Could not restore GradScaler state ({type(exc).__name__}: {exc}). "
                "Continuing with fresh scaler."
            )

    return CheckpointLoadResult(
        checkpoint_path = str(checkpoint_path),
        iteration       = int(payload["iteration"]),
        next_iteration  = int(payload["next_iteration"]),
        train_loss      = payload.get("train_loss"),
        val_loss        = payload.get("val_loss"),
        best_val_loss   = payload.get("best_val_loss"),
        tokens_seen     = int(payload["tokens_seen"]),
        loaded_at       = datetime.now(tz=timezone.utc).isoformat(),
    )


# ---------------------------------------------------------------------------
# Conditional resume helper
# ---------------------------------------------------------------------------


def maybe_resume_training(
    *,
    model,
    optimizer,
    train_config: dict[str, Any],
    device: str,
    scaler=None,
) -> CheckpointLoadResult | None:
    """Load and restore a checkpoint if resume is enabled in config.

    Args:
        model:        ``LocalForgeSLM`` instance.
        optimizer:    ``torch.optim.AdamW`` instance.
        train_config: Training config dictionary.
        device:       Resolved device string.
        scaler:       Optional ``GradScaler``.

    Returns:
        CheckpointLoadResult if resume was performed, ``None`` otherwise.

    Raises:
        CheckpointError: If resume is enabled but the checkpoint file is
                         missing or invalid.
    """
    if not bool(train_config.get("resume_from_checkpoint", False)):
        return None

    resume_path = train_config.get("resume_checkpoint_path", "checkpoints/latest.pt")
    print_warning(
        f"Resume training is enabled. "
        f"Loading checkpoint: {resume_path}"
    )

    result = load_training_checkpoint(
        model           = model,
        optimizer       = optimizer,
        checkpoint_path = resume_path,
        device          = device,
        scaler          = scaler,
    )

    print_config_table(
        "Resumed from Checkpoint",
        {
            "checkpoint_path": result.checkpoint_path,
            "iteration":       result.iteration,
            "next_iteration":  result.next_iteration,
            "train_loss":      f"{result.train_loss:.4f}" if result.train_loss is not None else "N/A",
            "val_loss":        f"{result.val_loss:.4f}" if result.val_loss is not None else "N/A",
            "best_val_loss":   f"{result.best_val_loss:.4f}" if result.best_val_loss is not None else "N/A",
            "tokens_seen":     f"{result.tokens_seen:,}",
        },
    )

    return result


# ---------------------------------------------------------------------------
# Checkpoint JSONL log record builder
# ---------------------------------------------------------------------------


def build_checkpoint_log_record(result: CheckpointSaveResult) -> dict[str, Any]:
    """Build a lightweight JSONL record for a checkpoint save event.

    Args:
        result: Populated :class:`CheckpointSaveResult`.

    Returns:
        dict: Record ready for ``append_jsonl_log`` in ``src/train.py``.
    """
    return {
        "type":             "checkpoint",
        "created_at":       result.saved_at,
        "checkpoint_type":  result.checkpoint_type,
        "pt_path":          result.pt_path,
        "safetensors_path": result.safetensors_path,
        "iteration":        result.iteration,
        "train_loss":       result.train_loss,
        "val_loss":         result.val_loss,
        "best_val_loss":    result.best_val_loss,
        "tokens_seen":      result.tokens_seen,
    }


# ---------------------------------------------------------------------------
# Checkpoint readiness check
# ---------------------------------------------------------------------------


def run_checkpoint_readiness_check() -> dict[str, Any]:
    """Validate checkpoint configuration without saving or loading weights.

    Returns:
        dict: Checkpoint paths and safetensors availability.

    Raises:
        CheckpointError: If config is invalid.
    """
    safe_print_step("validation", "💾 Checkpoint Readiness Check")

    train_config = load_train_config()
    validate_checkpoint_config(train_config)
    paths = get_checkpoint_paths(train_config)

    safetensors_available = save_safetensors_file is not None

    print_config_table(
        "Checkpoint Paths",
        {
            "checkpoint_dir":      paths.checkpoint_dir,
            "latest_pt":           paths.latest_pt,
            "best_pt":             paths.best_pt,
            "latest_safetensors":  paths.latest_safetensors or "N/A",
            "best_safetensors":    paths.best_safetensors or "N/A",
            "resume_path":         paths.resume_path,
            "safetensors_available": safetensors_available,
        },
    )

    print_success("Checkpoint configuration is valid.")
    print_warning("This check does not save or load model weights.")

    return {
        "checkpoint_dir":        paths.checkpoint_dir,
        "latest_pt":             paths.latest_pt,
        "best_pt":               paths.best_pt,
        "latest_safetensors":    paths.latest_safetensors,
        "best_safetensors":      paths.best_safetensors,
        "resume_path":           paths.resume_path,
        "safetensors_available": safetensors_available,
    }


# ---------------------------------------------------------------------------
# Module entry point
# ---------------------------------------------------------------------------


def main() -> int:
    """Run the checkpoint readiness check when invoked as a module.

    Returns:
        int: 0 on success, 1 on handled error.
    """
    from src.errors import format_exception_message

    try:
        run_checkpoint_readiness_check()
        return 0
    except (CheckpointError, ValidationError) as exc:
        print_error(
            format_exception_message(exc),
            tip="Fix the checkpoint config issue above and retry.",
        )
        return 1
    except Exception as exc:  # noqa: BLE001
        print_error(
            format_exception_message(exc),
            tip="Run with --debug for the full traceback.",
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
