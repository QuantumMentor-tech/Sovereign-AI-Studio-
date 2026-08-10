"""
Safetensors model detector — Step 32.
Reads only the bounded JSON header. Never loads tensor data.
"""
from __future__ import annotations
import json
import struct
from pathlib import Path
from typing import Optional

__all__ = ["detect_safetensors", "inspect_safetensors", "SafetensorsResult"]

_ST_EXTENSIONS = frozenset({".safetensors"})
_ST_INDEX_NAMES = frozenset({"model.safetensors.index.json", "model.safetensors"})
_MAX_HEADER_BYTES = 4 * 1024 * 1024  # 4 MiB


class SafetensorsResult:
    def __init__(
        self,
        valid: bool,
        tensor_count: Optional[int] = None,
        architecture_hint: Optional[str] = None,
        parameter_count: Optional[int] = None,
        is_sharded: bool = False,
        shard_count: Optional[int] = None,
        metadata_confidence: str = "unknown",
        warnings: Optional[list[str]] = None,
    ) -> None:
        self.valid = valid
        self.tensor_count = tensor_count
        self.architecture_hint = architecture_hint
        self.parameter_count = parameter_count
        self.is_sharded = is_sharded
        self.shard_count = shard_count
        self.metadata_confidence = metadata_confidence
        self.warnings = warnings or []


def detect_safetensors(path: Path) -> bool:
    """Return True if path is a .safetensors file (extension check)."""
    return path.suffix.lower() in _ST_EXTENSIONS


def inspect_safetensors(path: Path, max_header_bytes: int = _MAX_HEADER_BYTES) -> SafetensorsResult:
    """
    Inspect safetensors header. Reads only the JSON header length + JSON.
    Never reads tensor data.
    """
    warnings: list[str] = []
    try:
        with open(path, "rb") as f:
            # First 8 bytes: header size as uint64 LE
            size_bytes = f.read(8)
            if len(size_bytes) < 8:
                return SafetensorsResult(valid=False, warnings=["Truncated safetensors header"])
            header_size = struct.unpack_from("<Q", size_bytes)[0]

            if header_size == 0:
                return SafetensorsResult(valid=False, warnings=["Empty safetensors header"])
            if header_size > max_header_bytes:
                return SafetensorsResult(
                    valid=False,
                    warnings=[f"Safetensors header too large: {header_size}"],
                )

            header_bytes = f.read(header_size)
            if len(header_bytes) < header_size:
                return SafetensorsResult(valid=False, warnings=["Truncated safetensors JSON"])

        # Parse header JSON
        try:
            header = json.loads(header_bytes.decode("utf-8", errors="replace"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return SafetensorsResult(valid=False, warnings=["Invalid safetensors JSON header"])

        if not isinstance(header, dict):
            return SafetensorsResult(valid=False, warnings=["Safetensors header is not a JSON object"])

        # Extract metadata
        meta = header.get("__metadata__", {})
        if not isinstance(meta, dict):
            meta = {}

        # Count tensors (all keys except __metadata__)
        tensor_keys = [k for k in header if k != "__metadata__"]
        tensor_count = len(tensor_keys)

        # Architecture hint from metadata
        arch = meta.get("model_type") or meta.get("architecture")
        if arch:
            arch = str(arch)[:64]

        # Rough parameter estimate from tensor shapes (if available)
        param_count: Optional[int] = None
        total_params = 0
        for k, v in header.items():
            if k == "__metadata__":
                continue
            if isinstance(v, dict) and "shape" in v:
                shape = v["shape"]
                if isinstance(shape, list) and all(isinstance(s, int) for s in shape):
                    p = 1
                    for s in shape:
                        p *= s
                    total_params += p
        if total_params > 0:
            param_count = total_params

        return SafetensorsResult(
            valid=True,
            tensor_count=tensor_count,
            architecture_hint=arch,
            parameter_count=param_count,
            is_sharded=False,
            metadata_confidence="verified",
            warnings=warnings,
        )

    except OSError as exc:
        return SafetensorsResult(valid=False, warnings=[f"IO error: {type(exc).__name__}"])
    except Exception as exc:
        return SafetensorsResult(valid=False, warnings=[f"Parse error: {type(exc).__name__}"])


def detect_sharded_safetensors(directory: Path, max_file_bytes: int) -> SafetensorsResult:
    """
    Detect a sharded safetensors package in a directory.
    Reads only the index JSON, never tensor data.
    """
    index_path = directory / "model.safetensors.index.json"
    if not index_path.exists():
        return SafetensorsResult(valid=False)

    warnings: list[str] = []
    try:
        size = index_path.stat().st_size
        if size > max_file_bytes:
            return SafetensorsResult(valid=False, warnings=["Index file too large"])

        with open(index_path, "r", encoding="utf-8", errors="replace") as f:
            index = json.load(f)

        if not isinstance(index, dict):
            return SafetensorsResult(valid=False, warnings=["Invalid index JSON"])

        # Count unique shard files
        weight_map = index.get("weight_map", {})
        if not isinstance(weight_map, dict):
            return SafetensorsResult(valid=False, warnings=["Invalid weight_map"])

        shard_files = set(weight_map.values())
        shard_count = len(shard_files)

        # Metadata
        meta = index.get("metadata", {})
        if not isinstance(meta, dict):
            meta = {}

        total_size: Optional[int] = None
        if "total_size" in meta:
            try:
                total_size = int(meta["total_size"])
            except (ValueError, TypeError):
                pass

        return SafetensorsResult(
            valid=True,
            is_sharded=True,
            shard_count=shard_count,
            tensor_count=len(weight_map),
            metadata_confidence="reported",
            warnings=warnings,
        )

    except (OSError, json.JSONDecodeError) as exc:
        return SafetensorsResult(valid=False, warnings=[f"Index read error: {type(exc).__name__}"])
