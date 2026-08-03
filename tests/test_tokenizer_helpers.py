"""
ForgeMind Studio — tests/test_tokenizer_helpers.py

Tests for tokenizer helper utilities.
Skips gracefully when data/processed/tokenizer.json does not exist.
Never trains the tokenizer.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from src.paths import PROJECT_ROOT

TOKENIZER_PATH = PROJECT_ROOT / "data" / "processed" / "tokenizer.json"


def _skip_if_no_tokenizer():
    if not TOKENIZER_PATH.is_file():
        pytest.skip("data/processed/tokenizer.json not found — skipping tokenizer tests")


def test_tokenizer_file_exists_or_skip():
    """Verify the tokenizer file exists, or skip."""
    _skip_if_no_tokenizer()
    assert TOKENIZER_PATH.is_file()
    assert TOKENIZER_PATH.stat().st_size > 0


def test_load_tokenizer_if_available():
    """load_tokenizer returns a non-None object when file exists."""
    _skip_if_no_tokenizer()
    from src.tokenizer_io import load_tokenizer
    tokenizer = load_tokenizer(TOKENIZER_PATH)
    assert tokenizer is not None


def test_encode_decode_roundtrip_if_tokenizer_available():
    """encode_text returns non-empty token IDs; tokenizer.decode returns a string."""
    _skip_if_no_tokenizer()
    from src.tokenizer_io import load_tokenizer, encode_text
    tokenizer = load_tokenizer(TOKENIZER_PATH)

    token_ids = encode_text(tokenizer, "Hello world")
    assert isinstance(token_ids, list)
    assert len(token_ids) > 0
    assert all(isinstance(t, int) for t in token_ids)

    decoded = tokenizer.decode(token_ids)
    assert isinstance(decoded, str)


def test_tokenizer_vocab_size_if_available():
    """tokenizer_vocab_size returns a positive integer."""
    _skip_if_no_tokenizer()
    from src.tokenizer_io import load_tokenizer, tokenizer_vocab_size
    tokenizer = load_tokenizer(TOKENIZER_PATH)
    vocab = tokenizer_vocab_size(tokenizer)
    assert isinstance(vocab, int)
    assert vocab > 0


def test_special_token_ids_returns_dict_if_available():
    """get_special_token_ids returns a dict mapping token strings to IDs."""
    _skip_if_no_tokenizer()
    from src.tokenizer_io import load_tokenizer, get_special_token_ids
    tokenizer = load_tokenizer(TOKENIZER_PATH)
    result = get_special_token_ids(tokenizer, ["<eos>", "<bos>", "<pad>"])
    assert isinstance(result, dict)
    assert "<eos>" in result
