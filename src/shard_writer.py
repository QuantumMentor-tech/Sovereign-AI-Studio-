"""
ForgeMind Studio — shard_writer.py

Phase 2, Step 7: Binary Token Shard Generation.

This module converts the cleaned text corpus into compact binary files
that future training code can read efficiently with NumPy memmap.

Pipeline:
  1. Load ``data/processed/corpus_clean.txt``  (from Step 5)
  2. Load ``data/processed/tokenizer.json``    (from Step 6)
  3. Encode the full corpus into token IDs.
  4. Choose an efficient dtype (uint16 or uint32).
  5. Split into training and validation arrays.
  6. Write ``data/shards/train.bin`` and ``data/shards/val.bin``.
  7. Validate the written files byte-for-byte.
  8. Write ``data/shards/meta.json`` for future training code.
  9. Write ``data/shards/shard_report.json`` for human inspection.

What this module does NOT do:
  - Implement memmap batch loading     (Phase 2, Step 8)
  - Build a Transformer model          (Phase 3)
  - Run training or inference          (Phase 4 / Phase 5)

Run directly (requires corpus_clean.txt + tokenizer.json to exist):
    python -m src.shard_writer

Or via the full pipeline:
    python main.py --mode prepare-data
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import numpy as np

from src.config_loader import load_data_config, load_model_config
from src.console import (
    print_config_table,
    print_error,
    print_info,
    print_success,
    print_warning,
    safe_print_step,
)
from src.errors import DataPipelineError
from src.paths import PROJECT_ROOT
from src.tokenizer_io import encode_text, get_special_token_ids, load_tokenizer


# ---------------------------------------------------------------------------
# Result dataclass
# ---------------------------------------------------------------------------


@dataclass
class ShardWriteResult:
    """Structured summary returned after a successful shard generation run.

    All path fields use relative POSIX-style strings.
    """

    train_bin_path: str
    val_bin_path: str
    meta_path: str
    report_path: str
    total_tokens: int
    train_tokens: int
    val_tokens: int
    vocab_size: int
    dtype: str
    train_ratio: float


# ---------------------------------------------------------------------------
# Path helpers
# ---------------------------------------------------------------------------


def resolve_project_path(relative_path: str | Path) -> Path:
    """Resolve a relative config path under PROJECT_ROOT.

    Args:
        relative_path: A relative path string or Path from a config file.

    Returns:
        Path: Resolved absolute path under PROJECT_ROOT.

    Raises:
        DataPipelineError: If the path is absolute (machine-specific).
    """
    p = Path(relative_path)
    if p.is_absolute():
        raise DataPipelineError(
            f"Absolute paths are not allowed in config files. Found: {p}\n"
            "Use a path relative to the project root, "
            "e.g. 'data/shards/train.bin' instead of 'C:/...'"
        )
    # Also catch Windows drive-letter paths on non-Windows hosts
    s = str(p)
    if len(s) >= 2 and s[1] in (":", "/") and s[0].isalpha():
        raise DataPipelineError(
            f"Absolute paths are not allowed in config files. Found: {p}"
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
# Config validation
# ---------------------------------------------------------------------------


def validate_shard_config(
    data_config: dict[str, Any],
    model_config: dict[str, Any],
) -> None:
    """Validate required config fields before generating shards.

    Args:
        data_config:  Loaded data_config.json as a dict.
        model_config: Loaded model_config.json as a dict.

    Raises:
        DataPipelineError: On any missing or inconsistent field.
    """
    required_data_paths = [
        "clean_corpus_path",
        "tokenizer_path",
        "train_bin_path",
        "val_bin_path",
        "metadata_path",
    ]
    for field in required_data_paths:
        if field not in data_config:
            raise DataPipelineError(
                f"data_config.json is missing required field: '{field}'"
            )
        val = data_config[field]
        if not isinstance(val, str) or not val:
            raise DataPipelineError(
                f"data_config.json field '{field}' must be a non-empty string."
            )

    # metadata_path must end with .json
    meta_path = data_config.get("metadata_path", "")
    if not meta_path.endswith(".json"):
        raise DataPipelineError(
            f"data_config.json 'metadata_path' must end with .json. Got: {meta_path}"
        )

    # train_ratio
    train_ratio = data_config.get("train_ratio")
    if train_ratio is None:
        raise DataPipelineError("data_config.json is missing 'train_ratio'.")
    if not (0.0 < float(train_ratio) < 1.0):
        raise DataPipelineError(
            f"data_config.json 'train_ratio' must be between 0 and 1. Got: {train_ratio}"
        )

    # vocab_size in data_config
    data_vocab = data_config.get("vocab_size")
    if data_vocab is None:
        raise DataPipelineError("data_config.json is missing 'vocab_size'.")
    if not isinstance(data_vocab, int) or data_vocab <= 255:
        raise DataPipelineError(
            f"data_config.json 'vocab_size' must be an integer > 255. Got: {data_vocab}"
        )

    # vocab_size in model_config
    model_vocab = model_config.get("vocab_size")
    if model_vocab is None:
        raise DataPipelineError("model_config.json is missing 'vocab_size'.")
    if data_vocab != model_vocab:
        raise DataPipelineError(
            f"data_config.vocab_size must match model_config.vocab_size. "
            f"Found {data_vocab} and {model_vocab}."
        )

    # block_size
    block_size = model_config.get("block_size")
    if block_size is None:
        raise DataPipelineError("model_config.json is missing 'block_size'.")
    if not isinstance(block_size, int) or block_size <= 0:
        raise DataPipelineError(
            f"model_config.json 'block_size' must be a positive integer. Got: {block_size}"
        )


# ---------------------------------------------------------------------------
# Corpus reader
# ---------------------------------------------------------------------------


def read_clean_corpus(corpus_path: Path) -> str:
    """Read the cleaned text corpus into memory.

    Args:
        corpus_path: Path to ``corpus_clean.txt``.

    Returns:
        str: Non-empty corpus text, stripped of leading/trailing whitespace.

    Raises:
        DataPipelineError: If the file is missing or empty.
    """
    if not corpus_path.exists():
        raise DataPipelineError(
            f"Cleaned corpus not found: {corpus_path}\n"
            "Run text cleaning first:  python main.py --mode prepare-data"
        )
    if not corpus_path.is_file():
        raise DataPipelineError(
            f"Expected a file but found a directory at: {corpus_path}"
        )

    text = corpus_path.read_text(encoding="utf-8", errors="replace").strip()

    if not text:
        raise DataPipelineError(
            f"Cleaned corpus is empty: {corpus_path}\n"
            "Re-run text cleaning with more input data."
        )

    return text


# ---------------------------------------------------------------------------
# Encoding
# ---------------------------------------------------------------------------


def encode_corpus_to_ids(text: str, tokenizer_path: Path) -> list[int]:
    """Load the tokenizer and encode the full corpus into token IDs.

    Args:
        text:           The cleaned corpus string.
        tokenizer_path: Path to the trained ``tokenizer.json``.

    Returns:
        list[int]: Token ID sequence for the entire corpus.

    Raises:
        DataPipelineError: If the tokenizer is missing or encoding fails.
    """
    tokenizer = load_tokenizer(tokenizer_path)
    ids = encode_text(tokenizer, text)
    if not ids:
        raise DataPipelineError(
            "Tokenizer produced an empty token sequence from the corpus. "
            "Check that the corpus is non-empty and the tokenizer is valid."
        )
    return ids


# ---------------------------------------------------------------------------
# Dtype selection
# ---------------------------------------------------------------------------


def choose_token_dtype(vocab_size: int) -> np.dtype:
    """Select the most compact integer dtype for the given vocabulary size.

    - ``uint16`` for vocab_size <= 65 535  (2 bytes per token)
    - ``uint32`` for larger vocabularies   (4 bytes per token)

    Args:
        vocab_size: Number of distinct token IDs.

    Returns:
        np.dtype: The selected NumPy dtype.
    """
    if vocab_size <= 65_535:
        return np.dtype("uint16")
    return np.dtype("uint32")


# ---------------------------------------------------------------------------
# Token-array splitting
# ---------------------------------------------------------------------------


def split_token_ids(
    token_ids: list[int],
    train_ratio: float,
    block_size: int,
) -> tuple[list[int], list[int]]:
    """Split a flat token-ID list into training and validation sequences.

    Both splits must contain at least ``block_size + 1`` tokens so that
    future batch loading can build input (``x``) and target (``y``) pairs.

    Args:
        token_ids:   Full token-ID sequence for the corpus.
        train_ratio: Fraction of tokens to place in the training split.
        block_size:  Context window size used by the model.

    Returns:
        tuple[list[int], list[int]]: ``(train_ids, val_ids)``

    Raises:
        DataPipelineError: If either split is too small for the block size.
    """
    total = len(token_ids)
    min_tokens = block_size + 2  # need at least block_size + 1 for x/y pairs

    if total < min_tokens:
        raise DataPipelineError(
            f"Total token count ({total}) is smaller than block_size + 2 ({min_tokens}). "
            "Add more text to data/input/ or reduce block_size in model_config.json."
        )

    split_idx = max(1, int(total * train_ratio))

    train_ids = token_ids[:split_idx]
    val_ids   = token_ids[split_idx:]

    if len(train_ids) < block_size + 1:
        raise DataPipelineError(
            f"Training split is too small for block_size ({block_size}). "
            f"Got {len(train_ids)} tokens. "
            "Add more text data or reduce block_size."
        )
    if len(val_ids) < block_size + 1:
        raise DataPipelineError(
            f"Validation split is too small for block_size ({block_size}). "
            f"Got {len(val_ids)} tokens. "
            "Add more text or reduce block_size in config/model_config.json.\n"
            "Alternatively, slightly increase train_ratio in config/data_config.json "
            "— but keep enough tokens for validation."
        )

    return train_ids, val_ids


# ---------------------------------------------------------------------------
# Binary writer
# ---------------------------------------------------------------------------


def write_bin_file(
    token_ids: list[int],
    output_path: Path,
    dtype: np.dtype,
) -> int:
    """Write a flat token-ID array to a raw binary file.

    The file contains only the raw token IDs in the chosen dtype — no
    headers, no metadata, no pickled data.  Future loading code reads it
    with ``numpy.fromfile(path, dtype=dtype)`` or ``numpy.memmap``.

    Args:
        token_ids:   Token ID list to write.
        output_path: Destination file path.
        dtype:       NumPy integer dtype (uint16 or uint32).

    Returns:
        int: Number of tokens written.

    Raises:
        DataPipelineError: If the list is empty or writing fails.
    """
    if not token_ids:
        raise DataPipelineError(
            f"Cannot write an empty token array to '{output_path}'."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        arr = np.array(token_ids, dtype=dtype)
        arr.tofile(output_path)
    except Exception as exc:
        raise DataPipelineError(
            f"Failed to write binary shard '{output_path}': {exc}"
        ) from exc

    return len(token_ids)


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def validate_written_bin(
    path: Path,
    expected_tokens: int,
    dtype: np.dtype,
) -> None:
    """Verify that a written .bin file has the expected byte size.

    Args:
        path:            Path to the .bin file.
        expected_tokens: Number of tokens that should have been written.
        dtype:           NumPy dtype used when writing.

    Raises:
        DataPipelineError: If the file is missing, empty, or the wrong size.
    """
    if not path.is_file():
        raise DataPipelineError(
            f"Expected shard file not found after write: {path}"
        )

    actual_bytes   = path.stat().st_size
    expected_bytes = expected_tokens * np.dtype(dtype).itemsize

    if actual_bytes == 0:
        raise DataPipelineError(
            f"Shard file is empty (0 bytes): {path}"
        )

    if actual_bytes != expected_bytes:
        raise DataPipelineError(
            f"Shard file size mismatch for '{path}'.\n"
            f"  Expected: {expected_bytes} bytes "
            f"({expected_tokens} tokens × {np.dtype(dtype).itemsize} bytes)\n"
            f"  Actual:   {actual_bytes} bytes\n"
            "The file may be corrupt. Delete it and re-run shard generation."
        )


# ---------------------------------------------------------------------------
# Metadata writer
# ---------------------------------------------------------------------------


def write_metadata(
    meta_path: Path,
    *,
    data_config: dict[str, Any],
    model_config: dict[str, Any],
    train_bin_path: Path,
    val_bin_path: Path,
    tokenizer_path: Path,
    train_tokens: int,
    val_tokens: int,
    total_tokens: int,
    dtype_name: str,
    special_token_ids: dict[str, int | None],
) -> None:
    """Save a JSON metadata file that future training code will read.

    Args:
        meta_path:         Destination path (``data/shards/meta.json``).
        data_config:       Loaded data_config dict.
        model_config:      Loaded model_config dict.
        train_bin_path:    Absolute path to ``train.bin``.
        val_bin_path:      Absolute path to ``val.bin``.
        tokenizer_path:    Absolute path to ``tokenizer.json``.
        train_tokens:      Number of tokens in the training split.
        val_tokens:        Number of tokens in the validation split.
        total_tokens:      Total corpus token count.
        dtype_name:        NumPy dtype name string (e.g. ``"uint16"``).
        special_token_ids: Mapping from special token string to ID.
    """
    meta_path.parent.mkdir(parents=True, exist_ok=True)

    meta: dict[str, Any] = {
        "project_name":    "ForgeMind Studio",
        "engine_name":     "NanoText-Core",
        "created_at":      datetime.now(timezone.utc).isoformat(),
        "format":          "raw_token_id_binary",
        "train_bin_path":  make_relative_path(train_bin_path),
        "val_bin_path":    make_relative_path(val_bin_path),
        "tokenizer_path":  make_relative_path(tokenizer_path),
        "vocab_size":      int(data_config.get("vocab_size", 0)),
        "dtype":           dtype_name,
        "total_tokens":    total_tokens,
        "train_tokens":    train_tokens,
        "val_tokens":      val_tokens,
        "train_ratio":     float(data_config.get("train_ratio", 0.9)),
        "block_size":      int(model_config.get("block_size", 256)),
        "special_token_ids": special_token_ids,
        "notes": [
            "Binary files contain raw token IDs only.",
            "Use numpy.fromfile or numpy.memmap with the specified dtype to read these shards.",
            "Batch loading is implemented in Phase 2, Step 8.",
        ],
    }

    meta_path.write_text(
        json.dumps(meta, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Shard report writer
# ---------------------------------------------------------------------------


def write_shard_report(
    report_path: Path,
    *,
    result: ShardWriteResult,
    data_config: dict[str, Any],
    model_config: dict[str, Any],
    special_token_ids: dict[str, int | None],
) -> None:
    """Save a human-readable JSON shard generation report.

    Args:
        report_path:       Destination path (``data/shards/shard_report.json``).
        result:            :class:`ShardWriteResult` from the pipeline run.
        data_config:       Loaded data_config dict.
        model_config:      Loaded model_config dict.
        special_token_ids: Mapping from special token string to ID.
    """
    report_path.parent.mkdir(parents=True, exist_ok=True)

    report: dict[str, Any] = {
        "project_name":    "ForgeMind Studio",
        "engine_name":     "NanoText-Core",
        "created_at":      datetime.now(timezone.utc).isoformat(),
        "total_tokens":    result.total_tokens,
        "train_tokens":    result.train_tokens,
        "val_tokens":      result.val_tokens,
        "train_ratio":     result.train_ratio,
        "dtype":           result.dtype,
        "vocab_size":      result.vocab_size,
        "block_size":      int(model_config.get("block_size", 256)),
        "train_bin_path":  result.train_bin_path,
        "val_bin_path":    result.val_bin_path,
        "meta_path":       result.meta_path,
        "tokenizer_path":  make_relative_path(
            resolve_project_path(data_config.get("tokenizer_path", ""))
        ),
        "special_token_ids": special_token_ids,
        "readiness_note": (
            "Shard files are created. "
            "Memmap batch loading will be implemented in Phase 2, Step 8."
        ),
    }

    report_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Main pipeline
# ---------------------------------------------------------------------------


def run_shard_generation_pipeline() -> dict[str, Any]:
    """Encode the cleaned corpus and write binary token shard files.

    Returns:
        dict: Summary of the pipeline run.

    Raises:
        DataPipelineError: On any unrecoverable error.
    """
    safe_print_step("data", "Binary Token Shard Generation")

    # ------------------------------------------------------------------
    # Load configs
    # ------------------------------------------------------------------
    try:
        data_config  = load_data_config()
        model_config = load_model_config()
    except Exception as exc:
        raise DataPipelineError(
            f"Failed to load config: {exc}"
        ) from exc

    # ------------------------------------------------------------------
    # Validate config
    # ------------------------------------------------------------------
    validate_shard_config(data_config, model_config)

    # ------------------------------------------------------------------
    # Resolve paths
    # ------------------------------------------------------------------
    corpus_path      = resolve_project_path(data_config["clean_corpus_path"])
    tokenizer_path   = resolve_project_path(data_config["tokenizer_path"])
    train_bin_path   = resolve_project_path(data_config["train_bin_path"])
    val_bin_path     = resolve_project_path(data_config["val_bin_path"])
    meta_path        = resolve_project_path(data_config["metadata_path"])
    report_path      = resolve_project_path(
        str(Path(data_config.get("shard_dir", "data/shards")) / "shard_report.json")
    )

    vocab_size:  int   = int(data_config["vocab_size"])
    train_ratio: float = float(data_config["train_ratio"])
    block_size:  int   = int(model_config["block_size"])
    special_tokens     = list(data_config.get("special_tokens", ["<pad>", "<unk>", "<bos>", "<eos>"]))

    # Warn if existing shards will be replaced
    if train_bin_path.exists() or val_bin_path.exists():
        print_warning(
            "Existing train.bin / val.bin / meta.json will be replaced."
        )

    # ------------------------------------------------------------------
    # Read corpus
    # ------------------------------------------------------------------
    print_info(f"Loading corpus:    {make_relative_path(corpus_path)}")
    corpus_text = read_clean_corpus(corpus_path)
    print_info(f"Corpus size:       {len(corpus_text):,} characters")

    # ------------------------------------------------------------------
    # Encode
    # ------------------------------------------------------------------
    print_info(f"Loading tokenizer: {make_relative_path(tokenizer_path)}")
    token_ids = encode_corpus_to_ids(corpus_text, tokenizer_path)
    print_info(f"Total tokens:      {len(token_ids):,}")

    # ------------------------------------------------------------------
    # Choose dtype
    # ------------------------------------------------------------------
    dtype = choose_token_dtype(vocab_size)
    print_info(f"Token dtype:       {dtype}")

    # ------------------------------------------------------------------
    # Split
    # ------------------------------------------------------------------
    train_ids, val_ids = split_token_ids(token_ids, train_ratio, block_size)
    print_info(f"Train tokens:      {len(train_ids):,}")
    print_info(f"Val tokens:        {len(val_ids):,}")

    # ------------------------------------------------------------------
    # Write .bin files
    # ------------------------------------------------------------------
    write_bin_file(train_ids, train_bin_path, dtype)
    write_bin_file(val_ids,   val_bin_path,   dtype)

    # ------------------------------------------------------------------
    # Validate written files
    # ------------------------------------------------------------------
    validate_written_bin(train_bin_path, len(train_ids), dtype)
    validate_written_bin(val_bin_path,   len(val_ids),   dtype)

    # ------------------------------------------------------------------
    # Special token IDs
    # ------------------------------------------------------------------
    tokenizer    = load_tokenizer(tokenizer_path)
    special_ids  = get_special_token_ids(tokenizer, special_tokens)

    # ------------------------------------------------------------------
    # Write meta.json
    # ------------------------------------------------------------------
    write_metadata(
        meta_path,
        data_config=data_config,
        model_config=model_config,
        train_bin_path=train_bin_path,
        val_bin_path=val_bin_path,
        tokenizer_path=tokenizer_path,
        train_tokens=len(train_ids),
        val_tokens=len(val_ids),
        total_tokens=len(token_ids),
        dtype_name=str(dtype),
        special_token_ids=special_ids,
    )

    # ------------------------------------------------------------------
    # Build result and write shard_report.json
    # ------------------------------------------------------------------
    result = ShardWriteResult(
        train_bin_path=make_relative_path(train_bin_path),
        val_bin_path=make_relative_path(val_bin_path),
        meta_path=make_relative_path(meta_path),
        report_path=make_relative_path(report_path),
        total_tokens=len(token_ids),
        train_tokens=len(train_ids),
        val_tokens=len(val_ids),
        vocab_size=vocab_size,
        dtype=str(dtype),
        train_ratio=train_ratio,
    )

    write_shard_report(
        report_path,
        result=result,
        data_config=data_config,
        model_config=model_config,
        special_token_ids=special_ids,
    )

    # ------------------------------------------------------------------
    # Summary table
    # ------------------------------------------------------------------
    print_config_table(
        "Shard Generation Summary",
        {
            "Total tokens":    f"{result.total_tokens:,}",
            "Train tokens":    f"{result.train_tokens:,}",
            "Val tokens":      f"{result.val_tokens:,}",
            "Train ratio":     result.train_ratio,
            "Vocab size":      result.vocab_size,
            "Token dtype":     result.dtype,
            "train.bin":       result.train_bin_path,
            "val.bin":         result.val_bin_path,
            "meta.json":       result.meta_path,
            "shard_report":    result.report_path,
        },
    )

    print_success("Binary token shard generation completed successfully.")

    print_warning(
        "Memmap batch loading is not implemented in Step 7. "
        "It will be added in Phase 2, Step 8."
    )

    return asdict(result)


# ---------------------------------------------------------------------------
# Module entry point
# ---------------------------------------------------------------------------


def main() -> int:
    """Run shard generation and return an exit code."""
    try:
        run_shard_generation_pipeline()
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
