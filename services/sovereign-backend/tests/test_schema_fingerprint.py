"""
Schema fingerprint tests — Step 29.
Verifies deterministic SHA-256 fingerprinting of applied migration set.
"""
from __future__ import annotations
import pytest
from sovereign_backend.database.schema_fingerprint import (
    compute_fingerprint,
    compute_fingerprint_from_db,
    short_fingerprint,
    FINGERPRINT_SHORT_LENGTH,
)
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager


@pytest.fixture
async def ready_db(tmp_path) -> DatabaseManager:
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    return mgr


def test_fingerprint_is_64_char_hex():
    """compute_fingerprint returns 64-character hex string."""
    fp = compute_fingerprint([1], ["initial"], ["abc123"], 1)
    assert len(fp) == 64
    assert all(c in "0123456789abcdef" for c in fp)


def test_fingerprint_is_deterministic():
    """Same inputs always produce same fingerprint."""
    fp1 = compute_fingerprint([1, 2], ["a", "b"], ["x" * 64, "y" * 64], 2)
    fp2 = compute_fingerprint([1, 2], ["a", "b"], ["x" * 64, "y" * 64], 2)
    assert fp1 == fp2


def test_fingerprint_differs_with_different_versions():
    """Different applied versions produce different fingerprints."""
    fp1 = compute_fingerprint([1], ["a"], ["x" * 64], 1)
    fp2 = compute_fingerprint([1, 2], ["a", "b"], ["x" * 64, "y" * 64], 2)
    assert fp1 != fp2


def test_fingerprint_differs_with_different_checksums():
    """Different migration checksums produce different fingerprints."""
    fp1 = compute_fingerprint([1], ["initial"], ["aaa"], 1)
    fp2 = compute_fingerprint([1], ["initial"], ["bbb"], 1)
    assert fp1 != fp2


def test_fingerprint_empty_set():
    """Empty migration set produces a valid fingerprint (not None)."""
    fp = compute_fingerprint([], [], [], 0)
    assert isinstance(fp, str)
    assert len(fp) == 64


def test_short_fingerprint_correct_length():
    """short_fingerprint returns FINGERPRINT_SHORT_LENGTH chars."""
    fp = compute_fingerprint([1], ["a"], ["b"], 1)
    short = short_fingerprint(fp)
    assert len(short) == FINGERPRINT_SHORT_LENGTH
    assert fp.startswith(short)


@pytest.mark.asyncio
async def test_fingerprint_from_db_after_bootstrap(ready_db):
    """compute_fingerprint_from_db returns 64-char hex after bootstrap."""
    fp = compute_fingerprint_from_db(ready_db._config.db_path)
    assert fp is not None
    assert len(fp) == 64


@pytest.mark.asyncio
async def test_fingerprint_from_db_is_stable(ready_db):
    """Same database produces the same fingerprint on repeated calls."""
    fp1 = compute_fingerprint_from_db(ready_db._config.db_path)
    fp2 = compute_fingerprint_from_db(ready_db._config.db_path)
    assert fp1 == fp2


def test_fingerprint_from_db_returns_none_for_missing_file(tmp_path):
    """Returns None when database file does not exist."""
    fp = compute_fingerprint_from_db(tmp_path / "nonexistent.db")
    assert fp is None
