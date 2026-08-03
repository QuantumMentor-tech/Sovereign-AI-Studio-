"""
ForgeMind Studio — tokenizer_io.py

Phase 2, Step 6 support: Tokenizer save / load helpers.

This module provides a clean interface for saving and loading the custom
BPE tokenizer trained by ``src.tokenizer_train``.  All tokenizer I/O
goes through this module so the rest of the pipeline never needs to
touch the ``tokenizers`` library directly.

Public API
----------
save_tokenizer(tokenizer, path)
    Persist a trained ``tokenizers.Tokenizer`` to a JSON file.

load_tokenizer(path)
    Load a ``tokenizers.Tokenizer`` from a JSON file.

encode_text(tokenizer, text)
    Encode a string and return a list of integer token IDs.

get_special_token_ids(tokenizer, special_tokens)
    Return a ``{token_str: id | None}`` mapping for the given tokens.

tokenizer_vocab_size(tokenizer)
    Return the actual vocabulary size of a loaded tokenizer.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.errors import DataPipelineError


# ---------------------------------------------------------------------------
# Internal helper — lazy import guard
# ---------------------------------------------------------------------------


def _get_tokenizers_lib():
    """Import and return the ``tokenizers`` library, raising a friendly error
    if the package is not installed."""
    try:
        import tokenizers  # noqa: F401 (used via return value)
        return tokenizers
    except ImportError as exc:
        raise DataPipelineError(
            "The 'tokenizers' library is not installed.\n"
            "Run:  pip install -r requirements.txt"
        ) from exc


# ---------------------------------------------------------------------------
# Save / load
# ---------------------------------------------------------------------------


def save_tokenizer(tokenizer: Any, path: Path) -> None:
    """Save a trained tokenizer to a JSON file.

    Args:
        tokenizer: A ``tokenizers.Tokenizer`` instance.
        path:      Destination file path (parent dirs are created if absent).

    Raises:
        DataPipelineError: On I/O failure.
    """
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        tokenizer.save(str(path))
    except Exception as exc:
        raise DataPipelineError(
            f"Failed to save tokenizer to '{path}': {exc}"
        ) from exc


def load_tokenizer(path: Path) -> Any:
    """Load a tokenizer from a JSON file saved by :func:`save_tokenizer`.

    Args:
        path: Path to the tokenizer JSON file.

    Returns:
        tokenizers.Tokenizer: A ready-to-use tokenizer object.

    Raises:
        DataPipelineError: If the file is missing, unreadable, or corrupt.
    """
    lib = _get_tokenizers_lib()

    if not path.is_file():
        raise DataPipelineError(
            f"Tokenizer file not found: {path}\n"
            "Run 'python main.py --mode prepare-data' to train the tokenizer."
        )

    try:
        return lib.Tokenizer.from_file(str(path))
    except Exception as exc:
        raise DataPipelineError(
            f"Failed to load tokenizer from '{path}': {exc}"
        ) from exc


# ---------------------------------------------------------------------------
# Encoding
# ---------------------------------------------------------------------------


def encode_text(tokenizer: Any, text: str) -> list[int]:
    """Encode a text string into a list of integer token IDs.

    Args:
        tokenizer: A ``tokenizers.Tokenizer`` instance.
        text:      The text to encode.

    Returns:
        list[int]: Token ID sequence.

    Raises:
        DataPipelineError: If encoding fails or produces an empty result.
    """
    try:
        encoding = tokenizer.encode(text)
        ids: list[int] = encoding.ids
    except Exception as exc:
        raise DataPipelineError(f"Tokenizer encode failed: {exc}") from exc

    if not ids:
        raise DataPipelineError(
            "Tokenizer produced an empty token sequence. "
            "Check that the corpus is non-empty and the tokenizer was trained correctly."
        )
    return ids


# ---------------------------------------------------------------------------
# Vocabulary helpers
# ---------------------------------------------------------------------------


def get_special_token_ids(
    tokenizer: Any,
    special_tokens: list[str],
) -> dict[str, int | None]:
    """Return a mapping from special token strings to their IDs.

    Tokens not present in the vocabulary are mapped to ``None``.

    Args:
        tokenizer:      A loaded ``tokenizers.Tokenizer`` instance.
        special_tokens: List of special token strings to look up.

    Returns:
        dict[str, int | None]: ``{token_str: id_or_None}``.
    """
    result: dict[str, int | None] = {}
    for token in special_tokens:
        try:
            token_id = tokenizer.token_to_id(token)
            result[token] = token_id  # None if absent
        except Exception:
            result[token] = None
    return result


def tokenizer_vocab_size(tokenizer: Any) -> int:
    """Return the actual vocabulary size of a loaded tokenizer.

    Args:
        tokenizer: A ``tokenizers.Tokenizer`` instance.

    Returns:
        int: Vocabulary size (number of distinct token IDs).
    """
    try:
        return tokenizer.get_vocab_size()
    except Exception as exc:
        raise DataPipelineError(
            f"Cannot determine tokenizer vocab size: {exc}"
        ) from exc
