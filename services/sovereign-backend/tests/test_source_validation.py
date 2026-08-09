"""Source validation tests — Step 28."""
import pytest
import tempfile
import pathlib
from sovereign_backend.registry.source_validation import (
    validate_source_path, refresh_availability, APPROVED_EXTS,
)
from sovereign_backend.registry.common import DENIED_EXTENSIONS


def test_denied_extensions_comprehensive():
    bad = {".exe", ".dll", ".bat", ".cmd", ".ps1", ".sh"}
    assert bad.issubset(DENIED_EXTENSIONS)


def test_denied_extensions_case_insensitive_via_ext_lower():
    # Our validation lowercases the extension
    assert ".exe" in DENIED_EXTENSIONS
    assert ".EXE".lower() in DENIED_EXTENSIONS


def test_model_approved_extensions():
    assert ".gguf" in APPROVED_EXTS["model"]
    assert ".safetensors" in APPROVED_EXTS["model"]


def test_dataset_approved_extensions():
    assert ".jsonl" in APPROVED_EXTS["dataset"]
    assert ".csv" in APPROVED_EXTS["dataset"]


def test_nonexistent_file_raises(tmp_path):
    with pytest.raises(ValueError, match="does not exist"):
        validate_source_path(str(tmp_path / "nonexistent.gguf"), "model")


def test_relative_path_raises():
    with pytest.raises(ValueError, match="absolute"):
        validate_source_path("relative/model.gguf", "model")


def test_denied_extension_raises(tmp_path):
    p = tmp_path / "bad.exe"
    p.write_bytes(b"MZ")
    with pytest.raises(ValueError, match="not allowed"):
        validate_source_path(str(p), "model")


def test_wrong_entity_extension_raises(tmp_path):
    p = tmp_path / "model.csv"  # CSV not valid for model
    p.write_bytes(b"data")
    with pytest.raises(ValueError, match="not approved"):
        validate_source_path(str(p), "model")


def test_symlink_raises(tmp_path):
    """Symlink rejection — skip on Windows if symlinks require elevation."""
    import sys, os
    real = tmp_path / "real.gguf"
    real.write_bytes(b"data")
    link = tmp_path / "link.gguf"
    try:
        link.symlink_to(real)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks require elevation on this platform")
    with pytest.raises(ValueError, match="symbolic"):
        validate_source_path(str(link), "model")


def test_valid_gguf_file(tmp_path):
    p = tmp_path / "model.gguf"
    p.write_bytes(b"GGUF" * 10)
    info = validate_source_path(str(p), "model")
    assert info.safe_name == "model.gguf"
    assert info.size_bytes > 0


def test_refresh_none_source_returns_unknown():
    avail, sn, sb = refresh_availability(None)
    assert avail == "unknown"
    assert sn is None


def test_refresh_missing_file():
    avail, sn, sb = refresh_availability("/nonexistent/path/model.gguf")
    assert avail == "missing"


def test_refresh_existing_file(tmp_path):
    p = tmp_path / "model.gguf"
    p.write_bytes(b"data")
    avail, sn, sb = refresh_availability(str(p))
    assert avail == "available"
    assert sn == "model.gguf"
    assert sb > 0
