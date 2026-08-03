"""
ForgeMind Studio — tokenizer_train.py

Phase 2, Step 6: Custom BPE Tokenizer Training.

This module trains a Byte-Pair Encoding (BPE) tokenizer on the cleaned
text corpus produced by ``src.data_prep`` (Step 5).

What this module does:
  - Load the cleaned corpus from ``data/processed/corpus_clean.txt``.
  - Train a BPE tokenizer using the ``tokenizers`` library.
  - Register the four special tokens: ``<pad>``, ``<unk>``, ``<bos>``, ``<eos>``.
  - Save the trained tokenizer to ``data/processed/tokenizer.json``.
  - Save a human-readable training report to
    ``data/processed/tokenizer_report.json``.

What this module does NOT do:
  - Encode the corpus into token IDs            (Step 7 — shard_writer)
  - Generate binary .bin shard files            (Step 7 — shard_writer)
  - Build a Transformer model                   (Phase 3)
  - Run training or inference                   (Phase 4 / Phase 5)

Run directly:
    python -m src.tokenizer_train

Or via the CLI:
    python main.py --mode prepare-data
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config_loader import load_data_config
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
from src.tokenizer_io import (
    get_special_token_ids,
    save_tokenizer,
    tokenizer_vocab_size,
)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _resolve(relative: str | Path) -> Path:
    """Resolve a relative config path under PROJECT_ROOT."""
    p = Path(relative)
    if p.is_absolute():
        raise DataPipelineError(
            f"Absolute paths are not allowed in config. Found: {p}"
        )
    return (PROJECT_ROOT / p).resolve()


def _make_relative(path: Path) -> str:
    """Return a portable relative path string, falling back to str(path)."""
    try:
        return path.relative_to(PROJECT_ROOT).as_posix()
    except ValueError:
        return str(path)


# ---------------------------------------------------------------------------
# Core training function
# ---------------------------------------------------------------------------


def train_bpe_tokenizer(
    corpus_path: Path,
    vocab_size: int,
    special_tokens: list[str],
) -> Any:
    """Train a BPE tokenizer on the cleaned corpus.

    Args:
        corpus_path:    Path to ``corpus_clean.txt``.
        vocab_size:     Target vocabulary size (including special tokens).
        special_tokens: List of special token strings (e.g. ``["<pad>", ...]``).

    Returns:
        tokenizers.Tokenizer: A fully trained tokenizer ready to save.

    Raises:
        DataPipelineError: If the corpus is missing, empty, or training fails.
    """
    try:
        from tokenizers import Tokenizer
        from tokenizers.models import BPE
        from tokenizers.trainers import BpeTrainer
        from tokenizers.pre_tokenizers import ByteLevel
        from tokenizers.decoders import ByteLevel as ByteLevelDecoder
    except ImportError as exc:
        raise DataPipelineError(
            "The 'tokenizers' library is not installed.\n"
            "Run:  pip install -r requirements.txt"
        ) from exc

    if not corpus_path.is_file():
        raise DataPipelineError(
            f"Cleaned corpus not found: {corpus_path}\n"
            "Run text cleaning first:  python main.py --mode prepare-data"
        )

    corpus_text = corpus_path.read_text(encoding="utf-8", errors="replace").strip()
    if not corpus_text:
        raise DataPipelineError(
            f"Cleaned corpus is empty: {corpus_path}\n"
            "Add more text to data/input/ and re-run text cleaning."
        )

    # Build tokenizer
    tokenizer = Tokenizer(BPE(unk_token="<unk>"))
    tokenizer.pre_tokenizer = ByteLevel(add_prefix_space=False)
    tokenizer.decoder = ByteLevelDecoder()

    trainer = BpeTrainer(
        vocab_size=vocab_size,
        special_tokens=special_tokens,
        show_progress=False,
    )

    try:
        tokenizer.train_from_iterator([corpus_text], trainer=trainer)
    except Exception as exc:
        raise DataPipelineError(
            f"BPE training failed: {exc}\n"
            "Check that the corpus is non-empty and the tokenizers library is installed."
        ) from exc

    return tokenizer


# ---------------------------------------------------------------------------
# Report writer
# ---------------------------------------------------------------------------


def write_tokenizer_report(
    report_path: Path,
    *,
    tokenizer_path: Path,
    corpus_path: Path,
    requested_vocab_size: int,
    actual_vocab_size: int,
    special_tokens: list[str],
    special_token_ids: dict[str, int | None],
) -> None:
    """Save a JSON tokenizer training report.

    Args:
        report_path:          Destination for the JSON report.
        tokenizer_path:       Where the tokenizer was saved.
        corpus_path:          Corpus file that was used for training.
        requested_vocab_size: Vocab size from config.
        actual_vocab_size:    Vocab size actually produced by training.
        special_tokens:       List of special token strings.
        special_token_ids:    Mapping of token → id.
    """
    report_path.parent.mkdir(parents=True, exist_ok=True)

    report: dict[str, Any] = {
        "project_name":          "ForgeMind Studio",
        "engine_name":           "NanoText-Core",
        "created_at":            datetime.now(timezone.utc).isoformat(),
        "tokenizer_type":        "bpe",
        "tokenizer_path":        _make_relative(tokenizer_path),
        "corpus_path":           _make_relative(corpus_path),
        "requested_vocab_size":  requested_vocab_size,
        "actual_vocab_size":     actual_vocab_size,
        "special_tokens":        special_tokens,
        "special_token_ids":     special_token_ids,
        "notes": [
            "Tokenizer was trained using Byte-Pair Encoding (BPE).",
            "Special tokens are registered at positions 0–3 (pad, unk, bos, eos).",
            "Actual vocab size may be smaller than requested if the corpus is small.",
        ],
    }

    report_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


# ---------------------------------------------------------------------------
# Pipeline entry point
# ---------------------------------------------------------------------------


def run_tokenizer_training_pipeline() -> dict[str, Any]:
    """Train a BPE tokenizer on the cleaned corpus and save all outputs.

    Returns:
        dict: Summary with keys ``tokenizer_path``, ``actual_vocab_size``, etc.

    Raises:
        DataPipelineError: On any unrecoverable error.
    """
    safe_print_step("tokenizer", "Custom BPE Tokenizer Training")

    # Load config
    try:
        config = load_data_config()
    except Exception as exc:
        raise DataPipelineError(
            f"Failed to load data config: {exc}"
        ) from exc

    corpus_path    = _resolve(config["clean_corpus_path"])
    tokenizer_path = _resolve(config["tokenizer_path"])
    report_path    = _resolve(
        str(Path(config.get("processed_dir", "data/processed")) / "tokenizer_report.json")
    )

    vocab_size:     int       = int(config.get("vocab_size", 16000))
    special_tokens: list[str] = list(config.get("special_tokens", ["<pad>", "<unk>", "<bos>", "<eos>"]))

    print_info(f"Corpus:       {_make_relative(corpus_path)}")
    print_info(f"Target vocab: {vocab_size}")
    print_info(f"Output:       {_make_relative(tokenizer_path)}")

    # Train
    tokenizer = train_bpe_tokenizer(corpus_path, vocab_size, special_tokens)

    # Save tokenizer
    save_tokenizer(tokenizer, tokenizer_path)

    # Collect stats
    actual_vocab = tokenizer_vocab_size(tokenizer)
    special_ids  = get_special_token_ids(tokenizer, special_tokens)

    # Save report
    write_tokenizer_report(
        report_path,
        tokenizer_path=tokenizer_path,
        corpus_path=corpus_path,
        requested_vocab_size=vocab_size,
        actual_vocab_size=actual_vocab,
        special_tokens=special_tokens,
        special_token_ids=special_ids,
    )

    if actual_vocab < vocab_size:
        print_warning(
            f"Actual vocabulary size ({actual_vocab}) is smaller than the "
            f"requested size ({vocab_size}). "
            "This is normal for small datasets. "
            "Add more diverse text to reach the full target vocabulary."
        )

    print_config_table(
        "Tokenizer Training Summary",
        {
            "Tokenizer type":     "BPE",
            "Requested vocab":    vocab_size,
            "Actual vocab":       actual_vocab,
            "Special tokens":     ", ".join(special_tokens),
            "Tokenizer file":     _make_relative(tokenizer_path),
            "Report file":        _make_relative(report_path),
        },
    )

    print_success("Custom BPE tokenizer training completed successfully.")

    print_warning(
        "Binary shard generation is the next step. "
        "Run 'python main.py --mode prepare-data' to continue the full pipeline."
    )

    return {
        "tokenizer_path":       _make_relative(tokenizer_path),
        "report_path":          _make_relative(report_path),
        "requested_vocab_size": vocab_size,
        "actual_vocab_size":    actual_vocab,
        "special_tokens":       special_tokens,
        "special_token_ids":    special_ids,
    }


# ---------------------------------------------------------------------------
# Module entry point
# ---------------------------------------------------------------------------


def main() -> int:
    """Run the tokenizer training pipeline and return an exit code."""
    try:
        run_tokenizer_training_pipeline()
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
