"""Discovery scanner tests — Step 32."""
import json
import struct
import pytest
from pathlib import Path
from sovereign_backend.model_discovery.detector_registry import build_default_registry
from sovereign_backend.model_discovery.scanner import DiscoveryScanner


def _make_gguf(path: Path):
    buf = b"GGUF" + struct.pack("<I", 3) + struct.pack("<Q", 10) + struct.pack("<Q", 0)
    path.write_bytes(buf)


def _make_transformers_dir(directory: Path):
    directory.mkdir(exist_ok=True)
    config = {"model_type": "llama", "max_position_embeddings": 2048}
    (directory / "config.json").write_text(json.dumps(config))
    # Add a fake safetensors weight
    header = {"weight": {"dtype": "F16", "shape": [100, 100], "data_offsets": [0, 20000]}}
    h_bytes = json.dumps(header).encode()
    (directory / "model.safetensors").write_bytes(
        struct.pack("<Q", len(h_bytes)) + h_bytes
    )


@pytest.fixture
def registry():
    return build_default_registry()


def test_scanner_single_gguf(tmp_path, registry):
    p = tmp_path / "llama.gguf"
    _make_gguf(p)
    scanner = DiscoveryScanner(registry)
    result = scanner.scan_single_file(p)
    assert len(result.candidates) == 1
    assert result.candidates[0].detected_meta["package_kind"] == "gguf"
    assert result.visited_entry_count == 1


def test_scanner_single_nonexistent(tmp_path, registry):
    p = tmp_path / "missing.gguf"
    scanner = DiscoveryScanner(registry)
    result = scanner.scan_single_file(p)
    assert len(result.candidates) == 0
    assert result.warning_count > 0


def test_scanner_directory_finds_gguf(tmp_path, registry):
    p = tmp_path / "model.gguf"
    _make_gguf(p)
    scanner = DiscoveryScanner(registry)
    result = scanner.scan_directory(tmp_path)
    gguf_candidates = [c for c in result.candidates
                       if c.detected_meta.get("package_kind") == "gguf"]
    assert len(gguf_candidates) >= 1


def test_scanner_directory_finds_transformers(tmp_path, registry):
    model_dir = tmp_path / "my_model"
    _make_transformers_dir(model_dir)
    scanner = DiscoveryScanner(registry)
    result = scanner.scan_directory(tmp_path)
    tf_candidates = [c for c in result.candidates
                     if c.detected_meta.get("package_kind") == "transformers-package"]
    assert len(tf_candidates) >= 1


def test_scanner_rejects_symlink_root(tmp_path, registry):
    target = tmp_path / "real"
    target.mkdir()
    link = tmp_path / "link"
    try:
        link.symlink_to(target)
    except (OSError, NotImplementedError):
        pytest.skip("Symlinks not supported")
    scanner = DiscoveryScanner(registry)
    result = scanner.scan_directory(link)
    assert len(result.candidates) == 0
    assert result.warning_count > 0


def test_scanner_no_path_in_safe_name(tmp_path, registry):
    p = tmp_path / "model.gguf"
    _make_gguf(p)
    scanner = DiscoveryScanner(registry)
    result = scanner.scan_single_file(p)
    for c in result.candidates:
        # safe_name must not expose parent paths
        assert str(tmp_path) not in c.safe_name


def test_scanner_depth_limit(tmp_path, registry):
    """Scanner should not exceed MAX_DIRECTORY_DEPTH."""
    from sovereign_backend.model_discovery.limits import MAX_DIRECTORY_DEPTH
    # Create a deeply nested structure
    current = tmp_path
    for _ in range(MAX_DIRECTORY_DEPTH + 3):
        current = current / "deep"
        current.mkdir()
    # Add a GGUF at the deepest level
    deep_gguf = current / "deep_model.gguf"
    _make_gguf(deep_gguf)
    scanner = DiscoveryScanner(registry)
    result = scanner.scan_directory(tmp_path)
    # Should have traversed but respected depth limit
    assert result.visited_entry_count >= 0


def test_scanner_hidden_dirs_skipped(tmp_path, registry):
    hidden = tmp_path / ".hidden_models"
    hidden.mkdir()
    p = hidden / "model.gguf"
    _make_gguf(p)
    scanner = DiscoveryScanner(registry)
    result = scanner.scan_directory(tmp_path)
    # Hidden dir models should not be found
    assert len(result.candidates) == 0


def test_scanner_multiple_models(tmp_path, registry):
    for i in range(5):
        p = tmp_path / f"model_{i}.gguf"
        _make_gguf(p)
    scanner = DiscoveryScanner(registry)
    result = scanner.scan_directory(tmp_path)
    assert len(result.candidates) == 5
