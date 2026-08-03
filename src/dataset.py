"""
ForgeMind Studio — dataset.py

Phase 2, Step 8: Memory-Mapped Batch Loading.

This module loads binary token shards produced by ``src.shard_writer``
(Step 7) and provides a reusable ``get_batch()`` function that the
future training engine will call.

Key design points:
  - NumPy memmap keeps shards on disk; only the requested slice is read.
  - ``get_batch()`` returns PyTorch long tensors on the requested device.
  - ``y`` is ``x`` shifted one token to the right (next-token prediction).
  - All validation is explicit — shape bugs are caught before training.

What this module does NOT do:
  - Build a Transformer model           (Phase 3)
  - Run a training or inference loop    (Phase 4 / Phase 5)
  - Retrain the tokenizer               (Step 6)
  - Regenerate shard files              (Step 7)

Run a smoke test directly:
    python -m src.dataset
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal

import numpy as np

from src.config_loader import load_model_config, load_train_config
from src.console import (
    print_config_table,
    print_error,
    print_info,
    print_success,
    print_warning,
    safe_print_step,
)
from src.device import get_default_device_name
from src.errors import DataPipelineError
from src.paths import PROJECT_ROOT

# ---------------------------------------------------------------------------
# Safe PyTorch import — do not crash at import time if torch is absent
# ---------------------------------------------------------------------------

try:
    import torch
except ImportError:
    torch = None  # type: ignore[assignment]

# ---------------------------------------------------------------------------
# Type alias
# ---------------------------------------------------------------------------

SplitName = Literal["train", "val"]


# ---------------------------------------------------------------------------
# Result dataclass
# ---------------------------------------------------------------------------


@dataclass
class DatasetBatchSummary:
    """Structured result from the batch-loader smoke test.

    Attributes:
        split:        ``"train"`` or ``"val"``.
        batch_size:   Number of sequences in the batch.
        block_size:   Length of each sequence.
        x_shape:      Shape of the input tensor  ``(batch_size, block_size)``.
        y_shape:      Shape of the target tensor ``(batch_size, block_size)``.
        x_dtype:      String representation of the tensor dtype.
        y_dtype:      String representation of the tensor dtype.
        device:       Device string where tensors reside.
        vocab_size:   Vocabulary size from shard metadata.
        shard_tokens: Total token count in the selected shard.
    """

    split: str
    batch_size: int
    block_size: int
    x_shape: tuple[int, int]
    y_shape: tuple[int, int]
    x_dtype: str
    y_dtype: str
    device: str
    vocab_size: int
    shard_tokens: int


# ---------------------------------------------------------------------------
# Path helpers
# ---------------------------------------------------------------------------


def resolve_project_path(relative_path: str | Path) -> Path:
    """Resolve a relative path under the project root.

    Args:
        relative_path: A relative path string or Path.

    Returns:
        Path: Resolved absolute path under PROJECT_ROOT.

    Raises:
        DataPipelineError: If the path is absolute (machine-specific).
    """
    p = Path(relative_path)
    if p.is_absolute():
        raise DataPipelineError(
            f"Absolute paths are not allowed. Found: {p}\n"
            "Use a relative path such as 'data/shards/meta.json'."
        )
    # Also catch Windows-style drive paths on non-Windows hosts
    s = str(p)
    if len(s) >= 2 and s[1] in (":", "/") and s[0].isalpha():
        raise DataPipelineError(
            f"Absolute paths are not allowed. Found: {p}"
        )
    return (PROJECT_ROOT / p).resolve()


def make_relative_path(path: Path) -> str:
    """Return a POSIX-style relative path string anchored at PROJECT_ROOT.

    Falls back to ``str(path)`` when the path is outside the project root.
    """
    try:
        return path.relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return str(path)


# ---------------------------------------------------------------------------
# Metadata loading and validation
# ---------------------------------------------------------------------------


def load_shard_metadata(
    meta_path: str | Path = "data/shards/meta.json",
) -> dict[str, Any]:
    """Load and return the shard metadata JSON file.

    Args:
        meta_path: Relative path to ``meta.json``.

    Returns:
        dict: Parsed metadata dictionary.

    Raises:
        DataPipelineError: If the file is missing, unreadable, or invalid JSON.
    """
    resolved = resolve_project_path(meta_path)

    if not resolved.exists():
        raise DataPipelineError(
            f"Shard metadata not found: {resolved}\n"
            "Run  python main.py --mode prepare-data  first."
        )
    if not resolved.is_file():
        raise DataPipelineError(
            f"Expected a file but found a directory at: {resolved}"
        )

    try:
        raw = resolved.read_text(encoding="utf-8")
    except OSError as exc:
        raise DataPipelineError(
            f"Cannot read shard metadata '{resolved}': {exc}"
        ) from exc

    try:
        data: Any = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise DataPipelineError(
            f"Invalid JSON in shard metadata '{resolved}': {exc}"
        ) from exc

    if not isinstance(data, dict):
        raise DataPipelineError(
            f"Shard metadata must be a JSON object, got {type(data).__name__}."
        )

    return data


def validate_shard_metadata(meta: dict[str, Any]) -> None:
    """Validate that all required fields are present and consistent.

    Args:
        meta: Metadata dictionary loaded by :func:`load_shard_metadata`.

    Raises:
        DataPipelineError: On any missing or inconsistent field.
    """
    required_keys = [
        "format", "train_bin_path", "val_bin_path", "tokenizer_path",
        "vocab_size", "dtype", "total_tokens", "train_tokens", "val_tokens",
        "train_ratio", "block_size", "special_token_ids",
    ]
    for key in required_keys:
        if key not in meta:
            raise DataPipelineError(
                f"Invalid shard metadata: required field '{key}' is missing."
            )

    if meta["format"] != "raw_token_id_binary":
        raise DataPipelineError(
            f"Invalid shard metadata: format must be 'raw_token_id_binary', "
            f"got '{meta['format']}'."
        )

    for path_field in ("train_bin_path", "val_bin_path", "tokenizer_path"):
        val = meta[path_field]
        if not isinstance(val, str) or not val:
            raise DataPipelineError(
                f"Invalid shard metadata: '{path_field}' must be a non-empty string."
            )
        if Path(val).is_absolute():
            raise DataPipelineError(
                f"Invalid shard metadata: '{path_field}' must be a relative path, "
                f"got '{val}'."
            )

    vocab_size = meta["vocab_size"]
    if not isinstance(vocab_size, int) or vocab_size <= 255:
        raise DataPipelineError(
            f"Invalid shard metadata: vocab_size must be an integer > 255, "
            f"got {vocab_size!r}."
        )

    if meta["dtype"] not in ("uint16", "uint32"):
        raise DataPipelineError(
            f"Invalid shard metadata: dtype must be 'uint16' or 'uint32', "
            f"got '{meta['dtype']}'."
        )

    total   = meta["total_tokens"]
    train_t = meta["train_tokens"]
    val_t   = meta["val_tokens"]

    if total != train_t + val_t:
        raise DataPipelineError(
            f"Invalid shard metadata: total_tokens ({total}) must equal "
            f"train_tokens ({train_t}) + val_tokens ({val_t})."
        )

    block_size = meta["block_size"]
    if not isinstance(block_size, int) or block_size <= 0:
        raise DataPipelineError(
            f"Invalid shard metadata: block_size must be a positive integer, "
            f"got {block_size!r}."
        )

    if train_t <= block_size:
        raise DataPipelineError(
            f"Invalid shard metadata: train_tokens ({train_t}) must be greater "
            f"than block_size ({block_size})."
        )
    if val_t <= block_size:
        raise DataPipelineError(
            f"Invalid shard metadata: val_tokens ({val_t}) must be greater "
            f"than block_size ({block_size})."
        )

    train_ratio = meta["train_ratio"]
    if not (0.0 < float(train_ratio) < 1.0):
        raise DataPipelineError(
            f"Invalid shard metadata: train_ratio must be between 0 and 1, "
            f"got {train_ratio!r}."
        )

    if not isinstance(meta["special_token_ids"], dict):
        raise DataPipelineError(
            "Invalid shard metadata: special_token_ids must be a dictionary."
        )


# ---------------------------------------------------------------------------
# dtype helpers
# ---------------------------------------------------------------------------


def dtype_from_metadata(meta: dict[str, Any]) -> np.dtype:
    """Return the NumPy dtype encoded in the shard metadata.

    Args:
        meta: Validated metadata dictionary.

    Returns:
        np.dtype: ``np.uint16`` or ``np.uint32``.

    Raises:
        DataPipelineError: If the dtype string is unrecognised.
    """
    dtype_str = meta["dtype"]
    if dtype_str == "uint16":
        return np.dtype("uint16")
    if dtype_str == "uint32":
        return np.dtype("uint32")
    raise DataPipelineError(
        f"Unrecognised dtype in shard metadata: '{dtype_str}'. "
        "Expected 'uint16' or 'uint32'."
    )


# ---------------------------------------------------------------------------
# Binary file validation
# ---------------------------------------------------------------------------


def validate_bin_file(
    path: Path,
    expected_tokens: int,
    dtype: np.dtype,
) -> None:
    """Verify that a .bin shard file has the expected size.

    Args:
        path:            Absolute path to the .bin file.
        expected_tokens: Number of token IDs that should be in the file.
        dtype:           NumPy dtype used when writing the file.

    Raises:
        DataPipelineError: If the file is missing, empty, or the wrong size.
    """
    if not path.exists():
        raise DataPipelineError(
            f"Shard file not found: {path}\n"
            "Run  python main.py --mode prepare-data  to regenerate shards."
        )
    if not path.is_file():
        raise DataPipelineError(f"Expected a file at: {path}")

    actual_bytes   = path.stat().st_size
    expected_bytes = expected_tokens * np.dtype(dtype).itemsize

    if actual_bytes == 0:
        raise DataPipelineError(f"Shard file is empty: {path}")

    if actual_bytes != expected_bytes:
        raise DataPipelineError(
            f"Shard file size mismatch: {make_relative_path(path)}\n"
            f"  Expected: {expected_bytes} bytes "
            f"({expected_tokens} tokens × {np.dtype(dtype).itemsize} bytes)\n"
            f"  Actual:   {actual_bytes} bytes\n"
            "Delete the shard files and rerun  python main.py --mode prepare-data."
        )


# ---------------------------------------------------------------------------
# Memmap opener
# ---------------------------------------------------------------------------


def open_token_memmap(path: Path, dtype: np.dtype) -> np.memmap:
    """Open a shard file as a read-only NumPy memory map.

    The file is NOT loaded into RAM — only requested slices are read.

    Args:
        path:  Absolute path to the .bin file.
        dtype: NumPy dtype matching the file contents.

    Returns:
        np.memmap: Read-only memory-mapped array.
    """
    return np.memmap(path, dtype=dtype, mode="r")


# ---------------------------------------------------------------------------
# Split helpers
# ---------------------------------------------------------------------------


def get_split_path_and_count(
    meta: dict[str, Any],
    split: SplitName,
) -> tuple[Path, int]:
    """Return the resolved file path and token count for a named split.

    Args:
        meta:  Validated metadata dictionary.
        split: ``"train"`` or ``"val"``.

    Returns:
        tuple: ``(absolute_path, token_count)``

    Raises:
        DataPipelineError: If split is not ``"train"`` or ``"val"``.
    """
    if split == "train":
        return resolve_project_path(meta["train_bin_path"]), int(meta["train_tokens"])
    if split == "val":
        return resolve_project_path(meta["val_bin_path"]), int(meta["val_tokens"])
    raise DataPipelineError(
        f"Unknown split '{split}'. Must be 'train' or 'val'."
    )


# ---------------------------------------------------------------------------
# Device resolution
# ---------------------------------------------------------------------------


def resolve_torch_device(device: str | None = None) -> str:
    """Resolve the best compute device for tensor operations.

    Falls back to CPU gracefully if the requested device is unavailable.

    Args:
        device: ``"auto"``, ``"cuda"``, ``"mps"``, ``"cpu"``, or ``None``.

    Returns:
        str: A valid device string (``"cuda"``, ``"mps"``, or ``"cpu"``).

    Raises:
        DataPipelineError: If PyTorch is unavailable (raised lazily, only
                           when this function is actually called for tensor
                           creation) or if an unrecognised string is given.
    """
    if torch is None:
        raise DataPipelineError(
            "PyTorch is required for tensor operations but is not installed.\n"
            "Run:  pip install -r requirements.txt"
        )

    effective = device if device is not None else "auto"

    if effective in ("auto", None):
        return get_default_device_name()

    if effective == "cpu":
        return "cpu"

    if effective == "cuda":
        if torch.cuda.is_available():
            return "cuda"
        print_warning(
            "CUDA was requested but is not available. Falling back to CPU."
        )
        return "cpu"

    if effective == "mps":
        mps_ok = (
            hasattr(torch.backends, "mps")
            and torch.backends.mps.is_available()
        )
        if mps_ok:
            return "mps"
        print_warning(
            "MPS was requested but is not available. Falling back to CPU."
        )
        return "cpu"

    raise DataPipelineError(
        f"Unknown device '{effective}'. Must be 'auto', 'cuda', 'mps', or 'cpu'."
    )


# ---------------------------------------------------------------------------
# Random sampling
# ---------------------------------------------------------------------------


def sample_random_start_indices(
    shard_tokens: int,
    batch_size: int,
    block_size: int,
) -> np.ndarray:
    """Generate random start positions for a batch of token windows.

    Each start index ``s`` allows reading ``data[s : s + block_size + 1]``
    so that both ``x = chunk[:-1]`` and ``y = chunk[1:]`` are valid.

    Args:
        shard_tokens: Total token count in the shard.
        batch_size:   Number of sequences in the batch.
        block_size:   Length of each sequence.

    Returns:
        np.ndarray: Array of shape ``(batch_size,)`` with start indices.

    Raises:
        DataPipelineError: If the shard is too small for the requested size.
    """
    if batch_size <= 0:
        raise DataPipelineError(f"batch_size must be > 0, got {batch_size}.")
    if block_size <= 0:
        raise DataPipelineError(f"block_size must be > 0, got {block_size}.")
    if shard_tokens <= block_size + 1:
        raise DataPipelineError(
            f"Shard has {shard_tokens} tokens but needs at least "
            f"block_size + 2 = {block_size + 2} tokens. "
            "Add more text to data/input/ or reduce block_size."
        )

    max_start = shard_tokens - block_size - 1
    return np.random.randint(0, max_start, size=(batch_size,))


# ---------------------------------------------------------------------------
# Batch construction (NumPy only)
# ---------------------------------------------------------------------------


def build_xy_batch_from_memmap(
    data: np.memmap,
    starts: np.ndarray,
    block_size: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Build x / y NumPy arrays from a memory-mapped shard.

    For each start index ``s``, reads ``data[s : s + block_size + 1]``,
    then:
      * ``x = chunk[:-1]``  — input token IDs
      * ``y = chunk[1:]``   — shifted next-token targets

    Args:
        data:       Read-only memory-mapped token array.
        starts:     Start indices from :func:`sample_random_start_indices`.
        block_size: Sequence length.

    Returns:
        tuple: ``(x_np, y_np)`` — each of shape ``[batch_size, block_size]``.
    """
    batch_size = len(starts)
    x_rows: list[np.ndarray] = []
    y_rows: list[np.ndarray] = []

    for s in starts:
        chunk = np.array(data[s : s + block_size + 1], dtype=np.int64)
        x_rows.append(chunk[:-1])
        y_rows.append(chunk[1:])

    x_np = np.stack(x_rows, axis=0)
    y_np = np.stack(y_rows, axis=0)

    # Shape assertions
    assert x_np.ndim == 2,            f"x_np must be 2D, got shape {x_np.shape}"
    assert y_np.ndim == 2,            f"y_np must be 2D, got shape {y_np.shape}"
    assert x_np.shape == y_np.shape,  f"x and y shapes differ: {x_np.shape} vs {y_np.shape}"
    assert x_np.shape[0] == batch_size, f"Expected {batch_size} rows, got {x_np.shape[0]}"
    assert x_np.shape[1] == block_size, f"Expected block_size={block_size}, got {x_np.shape[1]}"
    assert y_np.shape[1] == block_size, f"Expected block_size={block_size}, got {y_np.shape[1]}"

    return x_np, y_np


# ---------------------------------------------------------------------------
# NumPy batch validation
# ---------------------------------------------------------------------------


def validate_np_batch(
    x_np: np.ndarray,
    y_np: np.ndarray,
    *,
    batch_size: int,
    block_size: int,
    vocab_size: int,
) -> None:
    """Validate shape and token-range of the NumPy batch before conversion.

    Args:
        x_np:       Input batch array.
        y_np:       Target batch array.
        batch_size: Expected number of rows.
        block_size: Expected sequence length.
        vocab_size: Vocabulary size (all token IDs must be < this).

    Raises:
        DataPipelineError: On any shape or value violation.
    """
    expected_shape = (batch_size, block_size)

    if x_np.shape != expected_shape:
        raise DataPipelineError(
            f"x_np shape mismatch: expected {expected_shape}, got {x_np.shape}."
        )
    if y_np.shape != expected_shape:
        raise DataPipelineError(
            f"y_np shape mismatch: expected {expected_shape}, got {y_np.shape}."
        )
    if x_np.ndim != 2:
        raise DataPipelineError(f"x_np must be 2D, got ndim={x_np.ndim}.")
    if y_np.ndim != 2:
        raise DataPipelineError(f"y_np must be 2D, got ndim={y_np.ndim}.")

    x_min, x_max = int(x_np.min()), int(x_np.max())
    y_min, y_max = int(y_np.min()), int(y_np.max())

    if x_min < 0:
        raise DataPipelineError(f"x_np contains negative token IDs (min={x_min}).")
    if y_min < 0:
        raise DataPipelineError(f"y_np contains negative token IDs (min={y_min}).")
    if x_max >= vocab_size:
        raise DataPipelineError(
            f"x_np contains token ID {x_max} which is >= vocab_size ({vocab_size}). "
            "Shards may have been generated with a different tokenizer."
        )
    if y_max >= vocab_size:
        raise DataPipelineError(
            f"y_np contains token ID {y_max} which is >= vocab_size ({vocab_size}). "
            "Shards may have been generated with a different tokenizer."
        )


# ---------------------------------------------------------------------------
# PyTorch tensor conversion
# ---------------------------------------------------------------------------


def numpy_to_torch_batch(
    x_np: np.ndarray,
    y_np: np.ndarray,
    device: str,
):
    """Convert validated NumPy arrays to PyTorch long tensors on ``device``.

    Args:
        x_np:   Input array of shape ``[batch_size, block_size]``.
        y_np:   Target array of shape ``[batch_size, block_size]``.
        device: Target device string (``"cpu"``, ``"cuda"``, ``"mps"``).

    Returns:
        tuple: ``(x, y)`` — both ``torch.long`` tensors.

    Raises:
        DataPipelineError: If PyTorch is not installed.
    """
    if torch is None:
        raise DataPipelineError(
            "PyTorch is required for tensor conversion but is not installed.\n"
            "Run:  pip install -r requirements.txt"
        )

    x = torch.tensor(x_np, dtype=torch.long).to(device)
    y = torch.tensor(y_np, dtype=torch.long).to(device)
    return x, y


# ---------------------------------------------------------------------------
# Public API: get_batch
# ---------------------------------------------------------------------------


def get_batch(
    split: SplitName,
    batch_size: int | None = None,
    block_size: int | None = None,
    device: str | None = None,
    meta_path: str | Path = "data/shards/meta.json",
):
    """Load one random batch of token sequences from the requested split.

    This is the primary entry point for the future training engine.

    Args:
        split:      ``"train"`` or ``"val"``.
        batch_size: Number of sequences per batch.  Defaults to
                    ``train_config["batch_size"]``.
        block_size: Sequence length.  Must be ``<= meta["block_size"]``.
                    Defaults to ``meta["block_size"]``.
        device:     Target device.  Defaults to ``"auto"``.
        meta_path:  Path to ``meta.json``.

    Returns:
        tuple: ``(x, y)`` — both ``torch.long`` tensors of shape
               ``[batch_size, block_size]``.

    Example::

        x, y = get_batch("train", batch_size=8, block_size=256, device="cuda")
    """
    # 1. Metadata
    meta = load_shard_metadata(meta_path)
    validate_shard_metadata(meta)

    # 2. Sizes — fall back to config / metadata defaults
    meta_block = int(meta["block_size"])
    vocab_size  = int(meta["vocab_size"])

    if block_size is None:
        block_size = meta_block
    elif block_size > meta_block:
        raise DataPipelineError(
            f"Requested block_size ({block_size}) is larger than the shard's "
            f"block_size ({meta_block}). "
            "Regenerate shards with a larger block_size, or use a smaller value."
        )

    if batch_size is None:
        try:
            train_cfg = load_train_config()
            batch_size = int(train_cfg.get("batch_size", 8))
        except Exception:
            batch_size = 8

    # 3. Device
    resolved_device = resolve_torch_device(device)

    # 4. Resolve split file
    shard_path, shard_tokens = get_split_path_and_count(meta, split)

    # 5. Validate .bin file
    dtype = dtype_from_metadata(meta)
    validate_bin_file(shard_path, shard_tokens, dtype)

    # 6. Open memmap
    data = open_token_memmap(shard_path, dtype)

    # 7. Sample and build NumPy batch
    starts = sample_random_start_indices(shard_tokens, batch_size, block_size)
    x_np, y_np = build_xy_batch_from_memmap(data, starts, block_size)

    # 8. Validate NumPy batch
    validate_np_batch(x_np, y_np, batch_size=batch_size, block_size=block_size, vocab_size=vocab_size)

    # 9. Convert to PyTorch tensors
    x, y = numpy_to_torch_batch(x_np, y_np, resolved_device)

    # 10. Final shape assertions
    assert x.ndim == 2,               f"x must be 2D, got ndim={x.ndim}"
    assert y.ndim == 2,               f"y must be 2D, got ndim={y.ndim}"
    assert x.shape == y.shape,        f"x.shape {x.shape} != y.shape {y.shape}"
    assert x.shape[0] == batch_size,  f"Expected batch_size={batch_size}, got {x.shape[0]}"
    assert x.shape[1] == block_size,  f"Expected block_size={block_size}, got {x.shape[1]}"

    return x, y


# ---------------------------------------------------------------------------
# Dataset summary helper
# ---------------------------------------------------------------------------


def get_dataset_summary(
    meta_path: str | Path = "data/shards/meta.json",
) -> dict[str, Any]:
    """Return a human-readable summary of the current shard dataset.

    Args:
        meta_path: Path to ``meta.json``.

    Returns:
        dict: Keys include vocab_size, dtype, block_size, token counts,
              and relative file paths.
    """
    meta = load_shard_metadata(meta_path)
    validate_shard_metadata(meta)

    dtype = dtype_from_metadata(meta)
    train_path, train_tokens = get_split_path_and_count(meta, "train")
    val_path,   val_tokens   = get_split_path_and_count(meta, "val")

    validate_bin_file(train_path, train_tokens, dtype)
    validate_bin_file(val_path,   val_tokens,   dtype)

    return {
        "format":          meta.get("format", "raw_token_id_binary"),
        "vocab_size":      int(meta["vocab_size"]),
        "dtype":           str(meta["dtype"]),
        "block_size":      int(meta["block_size"]),
        "total_tokens":    int(meta["total_tokens"]),
        "train_tokens":    int(meta["train_tokens"]),
        "val_tokens":      int(meta["val_tokens"]),
        "train_bin_path":  make_relative_path(train_path),
        "val_bin_path":    make_relative_path(val_path),
        "tokenizer_path":  meta.get("tokenizer_path", ""),
    }


# ---------------------------------------------------------------------------
# Smoke test
# ---------------------------------------------------------------------------


def run_batch_loader_smoke_test(
    batch_size: int | None = None,
    block_size: int | None = None,
    device: str | None = None,
) -> dict[str, Any]:
    """Load one train and one validation batch; print a formatted summary.

    Args:
        batch_size: Overrides train_config batch_size (capped at 4 for smoke test).
        block_size: Overrides meta block_size.
        device:     Target device string.

    Returns:
        dict: Summary including shapes, device, and dataset stats.

    Raises:
        DataPipelineError: On any metadata, file, or shape problem.
    """
    safe_print_step("data", "Memmap Batch Loader Smoke Test")

    # Dataset summary
    summary = get_dataset_summary()
    print_config_table("Dataset Summary", summary)

    # Determine smoke-test batch size (small to stay fast)
    if batch_size is None:
        try:
            train_cfg = load_train_config()
            batch_size = min(int(train_cfg.get("batch_size", 4)), 4)
        except Exception:
            batch_size = 4

    # Train batch
    print_info(f"Loading train batch  (batch_size={batch_size}) …")
    x_train, y_train = get_batch(
        "train",
        batch_size=batch_size,
        block_size=block_size,
        device=device,
    )
    train_device = str(x_train.device)
    print_config_table(
        "Train Batch",
        {
            "split":   "train",
            "x shape": str(tuple(x_train.shape)),
            "y shape": str(tuple(y_train.shape)),
            "dtype":   str(x_train.dtype),
            "device":  train_device,
            "x min":   int(x_train.min()),
            "x max":   int(x_train.max()),
        },
    )

    # Validation batch
    print_info(f"Loading val batch    (batch_size={batch_size}) …")
    x_val, y_val = get_batch(
        "val",
        batch_size=batch_size,
        block_size=block_size,
        device=device,
    )
    val_device = str(x_val.device)
    print_config_table(
        "Validation Batch",
        {
            "split":   "val",
            "x shape": str(tuple(x_val.shape)),
            "y shape": str(tuple(y_val.shape)),
            "dtype":   str(x_val.dtype),
            "device":  val_device,
            "x min":   int(x_val.min()),
            "x max":   int(x_val.max()),
        },
    )

    print_success("Memmap batch loading completed successfully.")

    print_warning(
        "Model architecture and training are not implemented yet. "
        "They begin in Phase 3 and Phase 4."
    )

    result = {
        "train_x_shape": tuple(x_train.shape),
        "train_y_shape": tuple(y_train.shape),
        "val_x_shape":   tuple(x_val.shape),
        "val_y_shape":   tuple(y_val.shape),
        "device":        train_device,
        "batch_size":    batch_size,
        "block_size":    int(x_train.shape[1]),
        "vocab_size":    summary["vocab_size"],
    }
    return result


# ---------------------------------------------------------------------------
# Module entry point
# ---------------------------------------------------------------------------


def main() -> int:
    """Run the batch-loader smoke test and return an exit code."""
    try:
        run_batch_loader_smoke_test()
        return 0
    except DataPipelineError as exc:
        print_error(str(exc))
        return 1
    except Exception as exc:  # noqa: BLE001
        print_error(
            f"Unexpected error: {exc}",
            tip="Run with --debug for the full traceback.",
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
