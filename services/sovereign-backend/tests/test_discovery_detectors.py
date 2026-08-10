"""Model format detector tests — Step 32. Uses fixture files."""
import json
import struct
import pytest
from pathlib import Path


# ── GGUF fixtures ─────────────────────────────────────────────────────────────

def _make_gguf(path: Path, version: int = 3, tensor_count: int = 100, kv_pairs: dict = None):
    """Create a minimal valid GGUF file for testing."""
    import io
    buf = io.BytesIO()
    # Magic
    buf.write(b"GGUF")
    # Version
    buf.write(struct.pack("<I", version))
    # Tensor count
    buf.write(struct.pack("<Q", tensor_count))
    # KV count
    kv = kv_pairs or {"general.architecture": "llama"}
    buf.write(struct.pack("<Q", len(kv)))
    # KV pairs
    for k, v in kv.items():
        # Write key
        key_bytes = k.encode("utf-8")
        buf.write(struct.pack("<Q", len(key_bytes)))
        buf.write(key_bytes)
        if isinstance(v, str):
            # Type 8 = string
            buf.write(struct.pack("<I", 8))
            val_bytes = v.encode("utf-8")
            buf.write(struct.pack("<Q", len(val_bytes)))
            buf.write(val_bytes)
        elif isinstance(v, int):
            # Type 4 = uint32
            buf.write(struct.pack("<I", 4))
            buf.write(struct.pack("<I", v))
    path.write_bytes(buf.getvalue())


def test_gguf_detect_valid(tmp_path):
    p = tmp_path / "model.gguf"
    _make_gguf(p)
    from sovereign_backend.model_discovery.detectors.gguf import detect_gguf
    assert detect_gguf(p)


def test_gguf_detect_wrong_extension(tmp_path):
    p = tmp_path / "model.bin"
    p.write_bytes(b"GGUF\x03\x00\x00\x00")
    from sovereign_backend.model_discovery.detectors.gguf import detect_gguf
    assert not detect_gguf(p)


def test_gguf_detect_wrong_magic(tmp_path):
    p = tmp_path / "model.gguf"
    p.write_bytes(b"NOTGGUF")
    from sovereign_backend.model_discovery.detectors.gguf import detect_gguf
    assert not detect_gguf(p)


def test_gguf_inspect_valid(tmp_path):
    p = tmp_path / "llama.gguf"
    _make_gguf(p, kv_pairs={
        "general.architecture": "llama",
        "general.name": "TestLlama",
        "llama.context_length": 4096,
    })
    from sovereign_backend.model_discovery.detectors.gguf import inspect_gguf
    from sovereign_backend.model_discovery.limits import MAX_GGUF_HEADER_BYTES
    result = inspect_gguf(p, MAX_GGUF_HEADER_BYTES)
    assert result.valid
    assert result.architecture_hint == "llama"
    assert result.metadata_confidence == "verified"


def test_gguf_inspect_malformed(tmp_path):
    p = tmp_path / "bad.gguf"
    p.write_bytes(b"GGUF\x03\x00\x00\x00" + b"\xff" * 16)
    from sovereign_backend.model_discovery.detectors.gguf import inspect_gguf
    result = inspect_gguf(p, 1024)
    # Should not crash — valid or invalid with warnings
    assert isinstance(result.valid, bool)


def test_gguf_inspect_unsupported_version(tmp_path):
    p = tmp_path / "future.gguf"
    buf = b"GGUF" + struct.pack("<I", 99) + struct.pack("<Q", 0) + struct.pack("<Q", 0)
    p.write_bytes(buf)
    from sovereign_backend.model_discovery.detectors.gguf import inspect_gguf
    result = inspect_gguf(p, 1024)
    assert not result.valid
    assert result.warnings


# ── Safetensors fixtures ──────────────────────────────────────────────────────

def _make_safetensors(path: Path, header: dict = None):
    """Create a minimal safetensors file."""
    h = header or {
        "__metadata__": {"model_type": "llama"},
        "model.embed_tokens.weight": {"dtype": "F16", "shape": [32000, 4096], "data_offsets": [0, 262144000]},
    }
    header_json = json.dumps(h).encode("utf-8")
    size_bytes = struct.pack("<Q", len(header_json))
    path.write_bytes(size_bytes + header_json + b"\x00" * 100)


def test_safetensors_detect_valid(tmp_path):
    p = tmp_path / "model.safetensors"
    _make_safetensors(p)
    from sovereign_backend.model_discovery.detectors.safetensors import detect_safetensors
    assert detect_safetensors(p)


def test_safetensors_inspect_valid(tmp_path):
    p = tmp_path / "model.safetensors"
    _make_safetensors(p)
    from sovereign_backend.model_discovery.detectors.safetensors import inspect_safetensors
    result = inspect_safetensors(p)
    assert result.valid
    assert result.tensor_count == 1


def test_safetensors_inspect_malformed(tmp_path):
    p = tmp_path / "bad.safetensors"
    p.write_bytes(b"\xff\xff\xff\xff\xff\xff\xff\xff" + b"not json{{{")
    from sovereign_backend.model_discovery.detectors.safetensors import inspect_safetensors
    result = inspect_safetensors(p)
    assert not result.valid


def test_safetensors_sharded_detection(tmp_path):
    # Create mock sharded index
    index = {
        "metadata": {"total_size": 7_000_000_000},
        "weight_map": {
            f"layer.{i}.weight": f"model-{i//10:05d}-of-00010.safetensors"
            for i in range(32)
        }
    }
    (tmp_path / "model.safetensors.index.json").write_text(json.dumps(index))
    from sovereign_backend.model_discovery.detectors.safetensors import detect_sharded_safetensors
    result = detect_sharded_safetensors(tmp_path, 4 * 1024 * 1024)
    assert result.valid
    assert result.is_sharded
    assert result.shard_count == 4  # 4 unique shard files (0-3)


# ── Transformers package fixtures ─────────────────────────────────────────────

def test_transformers_detect_valid(tmp_path):
    (tmp_path / "config.json").write_text(json.dumps({"model_type": "llama"}))
    from sovereign_backend.model_discovery.detectors.transformers import detect_transformers_package
    assert detect_transformers_package(tmp_path)


def test_transformers_detect_no_config(tmp_path):
    from sovereign_backend.model_discovery.detectors.transformers import detect_transformers_package
    assert not detect_transformers_package(tmp_path)


def test_transformers_inspect_valid(tmp_path):
    config = {
        "model_type": "llama",
        "architectures": ["LlamaForCausalLM"],
        "max_position_embeddings": 4096,
    }
    (tmp_path / "config.json").write_text(json.dumps(config))
    from sovereign_backend.model_discovery.detectors.transformers import inspect_transformers_package
    result = inspect_transformers_package(tmp_path)
    assert result.valid
    assert result.architecture_hint == "LlamaForCausalLM"
    assert result.context_length == 4096


def test_transformers_no_trust_remote_code(tmp_path):
    """Verify trust_remote_code is never actually called or set to True."""
    import inspect
    from sovereign_backend.model_discovery.detectors import transformers as tm
    src = inspect.getsource(tm)
    # Must not have trust_remote_code=True call
    assert "trust_remote_code=True" not in src
    # import AutoModel, from_pretrained etc must not appear
    assert "from_pretrained(" not in src
    assert "AutoModel" not in src


def test_transformers_no_python_import(tmp_path):
    """Verify no Python source files are imported."""
    import inspect
    from sovereign_backend.model_discovery.detectors import transformers as tm
    src = inspect.getsource(tm)
    assert "importlib" not in src
    assert "exec(" not in src
    assert "eval(" not in src


# ── PyTorch detector ──────────────────────────────────────────────────────────

def test_pytorch_detect_pt(tmp_path):
    p = tmp_path / "model.pt"
    p.write_bytes(b"\x80\x02c...")  # Fake pickle header
    from sovereign_backend.model_discovery.detectors.pytorch import detect_pytorch_file
    assert detect_pytorch_file(p)


def test_pytorch_detect_pth(tmp_path):
    p = tmp_path / "checkpoint.pth"
    p.write_bytes(b"\x80\x02c...")
    from sovereign_backend.model_discovery.detectors.pytorch import detect_pytorch_file
    assert detect_pytorch_file(p)


def test_pytorch_no_unpickle(tmp_path):
    """Verify torch.load and pickle are never called."""
    import inspect
    from sovereign_backend.model_discovery.detectors import pytorch as pt
    src = inspect.getsource(pt)
    assert "import torch" not in src
    assert "torch.load(" not in src
    assert "pickle.load(" not in src


def test_pytorch_bin_not_detected_with_config(tmp_path):
    """A .bin file next to config.json should not be classified as pytorch."""
    (tmp_path / "config.json").write_text('{"model_type": "llama"}')
    p = tmp_path / "pytorch_model.bin"
    p.write_bytes(b"\x80\x02")
    from sovereign_backend.model_discovery.detectors.pytorch import detect_pytorch_file
    assert not detect_pytorch_file(p)


# ── ONNX detector ─────────────────────────────────────────────────────────────

def test_onnx_detect(tmp_path):
    p = tmp_path / "model.onnx"
    p.write_bytes(b"\x08\x07")  # Proto field 1 varint
    from sovereign_backend.model_discovery.detectors.onnx import detect_onnx_file
    assert detect_onnx_file(p)


def test_onnx_no_graph_loading():
    import inspect
    from sovereign_backend.model_discovery.detectors import onnx as om
    src = inspect.getsource(om)
    assert "onnx.load" not in src
    assert "onnxruntime" not in src
