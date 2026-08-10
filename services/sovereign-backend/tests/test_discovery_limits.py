"""Discovery scan limits and path policy tests — Step 32."""
import pytest
from pathlib import Path
from sovereign_backend.model_discovery.limits import (
    MAX_DIRECTORY_DEPTH, MAX_VISITED_ENTRIES, MAX_DETECTED_CANDIDATES,
    MAX_SCAN_DURATION_SECONDS, MAX_METADATA_FILE_BYTES, MAX_GGUF_HEADER_BYTES,
    MAX_FILENAME_LENGTH, MAX_SAFE_DISPLAY_SEGMENTS,
)
from sovereign_backend.model_discovery.path_policy import (
    validate_scan_root, is_symlink_or_junction, is_within_root,
    safe_display_name, is_hidden, PathPolicyError,
)


def test_limits_sensible():
    assert MAX_DIRECTORY_DEPTH == 4
    assert MAX_VISITED_ENTRIES == 10_000
    assert MAX_DETECTED_CANDIDATES == 500
    assert MAX_SCAN_DURATION_SECONDS == 30.0
    assert MAX_METADATA_FILE_BYTES == 4 * 1024 * 1024
    assert MAX_GGUF_HEADER_BYTES == 16 * 1024 * 1024
    assert MAX_FILENAME_LENGTH == 255
    assert MAX_SAFE_DISPLAY_SEGMENTS == 2


def test_validate_scan_root_nonexistent(tmp_path):
    bad = tmp_path / "doesnotexist"
    with pytest.raises(PathPolicyError) as exc:
        validate_scan_root(bad)
    assert "not_found" in exc.value.code


def test_validate_scan_root_valid(tmp_path):
    result = validate_scan_root(tmp_path)
    assert result.is_absolute()
    assert result.exists()


def test_is_within_root(tmp_path):
    root = tmp_path
    child = tmp_path / "models" / "file.gguf"
    assert is_within_root(child, root)
    assert not is_within_root(Path("/etc/passwd"), root)


def test_safe_display_name_basic():
    name = safe_display_name(Path("/home/user/models/model.gguf"))
    assert "model.gguf" in name
    assert "/home/user" not in name


def test_safe_display_name_with_root(tmp_path):
    root = tmp_path
    child = tmp_path / "subdir" / "model.gguf"
    name = safe_display_name(child, root)
    assert "home" not in name
    assert "model.gguf" in name


def test_safe_display_name_truncation():
    long_name = "A" * 300 + ".gguf"
    path = Path(f"/tmp/{long_name}")
    name = safe_display_name(path)
    # Should not exceed limit
    assert len(name) <= MAX_FILENAME_LENGTH + 3  # +3 for "..."


def test_is_hidden_dotfile(tmp_path):
    hidden = tmp_path / ".hidden_dir"
    hidden.mkdir()
    assert is_hidden(hidden)


def test_is_hidden_normal(tmp_path):
    normal = tmp_path / "models"
    normal.mkdir()
    assert not is_hidden(normal)


def test_symlink_detection(tmp_path):
    target = tmp_path / "real_dir"
    target.mkdir()
    link = tmp_path / "link_dir"
    try:
        link.symlink_to(target)
        assert is_symlink_or_junction(link)
    except (OSError, NotImplementedError):
        pytest.skip("Symlink creation not supported")
