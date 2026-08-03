"""
ForgeMind Studio — tests/test_dataset_helpers.py

Tests for dataset/shard helper utilities.
Skips gracefully when shard files do not exist.
Never modifies shard files. CPU only.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from src.paths import PROJECT_ROOT

META_PATH  = PROJECT_ROOT / "data" / "shards" / "meta.json"
TRAIN_PATH = PROJECT_ROOT / "data" / "shards" / "train.bin"
VAL_PATH   = PROJECT_ROOT / "data" / "shards" / "val.bin"


def _skip_if_no_meta():
    if not META_PATH.is_file():
        pytest.skip("data/shards/meta.json not found — skipping shard tests")


def _skip_if_no_shards():
    if not TRAIN_PATH.is_file() or not VAL_PATH.is_file():
        pytest.skip("data/shards/train.bin or val.bin not found — skipping shard tests")


def test_shard_metadata_load_or_skip():
    """Load shard metadata JSON or skip."""
    _skip_if_no_meta()
    import json
    data = json.loads(META_PATH.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    assert "vocab_size" in data
    assert "block_size" in data


def test_dataset_summary_returns_dict_if_shards_available():
    """get_dataset_summary returns a dict with expected keys."""
    _skip_if_no_meta()
    _skip_if_no_shards()
    from src.dataset import get_dataset_summary
    summary = get_dataset_summary()
    assert isinstance(summary, dict)
    assert "vocab_size" in summary
    assert "train_tokens" in summary
    assert "val_tokens" in summary


def test_get_batch_train_shape_if_shards_available():
    """get_batch returns tensors of shape (batch, block)."""
    _skip_if_no_shards()
    pytest.importorskip("torch", reason="torch not installed")
    import torch
    from src.dataset import get_batch
    x, y = get_batch("train", batch_size=1, block_size=4, device="cpu")
    assert x.shape == (1, 4), f"Expected (1, 4), got {tuple(x.shape)}"
    assert y.shape == (1, 4), f"Expected (1, 4), got {tuple(y.shape)}"
    assert x.dtype == torch.long
    assert y.dtype == torch.long


def test_get_batch_val_shape_if_shards_available():
    """get_batch works for the validation split."""
    _skip_if_no_shards()
    pytest.importorskip("torch", reason="torch not installed")
    from src.dataset import get_batch
    x, y = get_batch("val", batch_size=1, block_size=4, device="cpu")
    assert x.shape == (1, 4)
    assert y.shape == (1, 4)
