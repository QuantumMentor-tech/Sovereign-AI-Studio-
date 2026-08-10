"""
Static detector registry — Step 32.
Statically registered, ordered deterministically.
No dynamic imports. No remote access.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

__all__ = ["DetectorRegistry", "DetectorRegistration", "build_default_registry"]


@dataclass
class DetectorRegistration:
    detector_id: str
    supported_package_kind: str
    supported_extensions: frozenset[str]
    source_kind: str  # "single-file" or "directory" or "both"
    # Returns True if detector should handle this path
    can_detect: Callable[[Path], bool]
    # Returns safe candidate dict or None
    inspect: Callable[[Path], Optional[dict]]


class DetectorRegistry:
    """Ordered static detector registry."""

    def __init__(self) -> None:
        self._detectors: list[DetectorRegistration] = []

    def register(self, registration: DetectorRegistration) -> None:
        self._detectors.append(registration)

    def get_file_detectors(self) -> list[DetectorRegistration]:
        return [d for d in self._detectors if d.source_kind in ("single-file", "both")]

    def get_directory_detectors(self) -> list[DetectorRegistration]:
        return [d for d in self._detectors if d.source_kind in ("directory", "both")]

    def detect_file(self, path: Path) -> Optional[DetectorRegistration]:
        """Return first matching detector for a file path."""
        for det in self.get_file_detectors():
            try:
                if det.can_detect(path):
                    return det
            except Exception:
                pass
        return None

    def detect_directory(self, path: Path) -> Optional[DetectorRegistration]:
        """Return first matching detector for a directory."""
        for det in self.get_directory_detectors():
            try:
                if det.can_detect(path):
                    return det
            except Exception:
                pass
        return None

    @property
    def count(self) -> int:
        return len(self._detectors)


def build_default_registry() -> DetectorRegistry:
    """Build the default static detector registry."""
    from sovereign_backend.model_discovery.detectors.gguf import detect_gguf, inspect_gguf
    from sovereign_backend.model_discovery.detectors.safetensors import (
        detect_safetensors, inspect_safetensors, detect_sharded_safetensors,
    )
    from sovereign_backend.model_discovery.detectors.transformers import (
        detect_transformers_package, inspect_transformers_package,
    )
    from sovereign_backend.model_discovery.detectors.pytorch import detect_pytorch_file, inspect_pytorch_file
    from sovereign_backend.model_discovery.detectors.onnx import detect_onnx_file, inspect_onnx_file
    from sovereign_backend.model_discovery.limits import MAX_GGUF_HEADER_BYTES, MAX_METADATA_FILE_BYTES

    registry = DetectorRegistry()

    # 1. GGUF — single file
    def gguf_inspect(path: Path) -> Optional[dict]:
        result = inspect_gguf(path, MAX_GGUF_HEADER_BYTES)
        if not result.valid:
            return None
        return {
            "package_kind": "gguf",
            "architecture_hint": result.architecture_hint,
            "quantization_hint": result.quantization_hint,
            "context_length": result.context_length,
            "parameter_count": result.parameter_count,
            "tensor_count": result.tensor_count,
            "format_label": f"GGUF v3",
            "runtime_compatibility": ["llama-cpp"],
            "metadata_confidence": result.metadata_confidence,
            "warnings": result.warnings,
        }

    registry.register(DetectorRegistration(
        detector_id="gguf-v1",
        supported_package_kind="gguf",
        supported_extensions=frozenset({".gguf"}),
        source_kind="single-file",
        can_detect=detect_gguf,
        inspect=gguf_inspect,
    ))

    # 2. Standalone safetensors — single file
    def st_file_inspect(path: Path) -> Optional[dict]:
        result = inspect_safetensors(path, MAX_METADATA_FILE_BYTES)
        if not result.valid:
            return None
        return {
            "package_kind": "safetensors-package",
            "architecture_hint": result.architecture_hint,
            "tensor_count": result.tensor_count,
            "parameter_count": result.parameter_count,
            "runtime_compatibility": ["transformers"],
            "metadata_confidence": result.metadata_confidence,
            "warnings": result.warnings,
        }

    registry.register(DetectorRegistration(
        detector_id="safetensors-file-v1",
        supported_package_kind="safetensors-package",
        supported_extensions=frozenset({".safetensors"}),
        source_kind="single-file",
        can_detect=detect_safetensors,
        inspect=st_file_inspect,
    ))

    # 3. Transformers directory
    def transformers_inspect(path: Path) -> Optional[dict]:
        result = inspect_transformers_package(path, MAX_METADATA_FILE_BYTES)
        if not result.valid:
            return None
        return {
            "package_kind": "transformers-package",
            "architecture_hint": result.architecture_hint,
            "context_length": result.context_length,
            "shard_count": result.shard_count,
            "runtime_compatibility": result.runtime_hints,
            "metadata_confidence": result.metadata_confidence,
            "warnings": result.warnings,
        }

    registry.register(DetectorRegistration(
        detector_id="transformers-dir-v1",
        supported_package_kind="transformers-package",
        supported_extensions=frozenset(),
        source_kind="directory",
        can_detect=detect_transformers_package,
        inspect=transformers_inspect,
    ))

    # 4. Sharded safetensors directory
    def st_dir_inspect(path: Path) -> Optional[dict]:
        result = detect_sharded_safetensors(path, MAX_METADATA_FILE_BYTES)
        if not result.valid:
            return None
        return {
            "package_kind": "safetensors-package",
            "shard_count": result.shard_count,
            "tensor_count": result.tensor_count,
            "runtime_compatibility": ["transformers"],
            "metadata_confidence": result.metadata_confidence,
            "warnings": result.warnings,
        }

    def is_sharded_st_dir(path: Path) -> bool:
        return (path / "model.safetensors.index.json").exists()

    registry.register(DetectorRegistration(
        detector_id="safetensors-sharded-v1",
        supported_package_kind="safetensors-package",
        supported_extensions=frozenset(),
        source_kind="directory",
        can_detect=is_sharded_st_dir,
        inspect=st_dir_inspect,
    ))

    # 5. PyTorch checkpoint — single file
    def pytorch_inspect(path: Path) -> Optional[dict]:
        result = inspect_pytorch_file(path)
        if not result.valid:
            return None
        return {
            "package_kind": "pytorch-checkpoint",
            "size_bytes": result.size_bytes,
            "runtime_compatibility": ["pytorch"],
            "metadata_confidence": "inferred",
            "warnings": result.warnings,
        }

    registry.register(DetectorRegistration(
        detector_id="pytorch-file-v1",
        supported_package_kind="pytorch-checkpoint",
        supported_extensions=frozenset({".pt", ".pth", ".bin"}),
        source_kind="single-file",
        can_detect=detect_pytorch_file,
        inspect=pytorch_inspect,
    ))

    # 6. ONNX — single file
    def onnx_inspect(path: Path) -> Optional[dict]:
        result = inspect_onnx_file(path)
        if not result.valid:
            return None
        return {
            "package_kind": "onnx-model",
            "size_bytes": result.size_bytes,
            "runtime_compatibility": ["onnx-runtime"],
            "metadata_confidence": "inferred",
            "warnings": result.warnings,
        }

    registry.register(DetectorRegistration(
        detector_id="onnx-file-v1",
        supported_package_kind="onnx-model",
        supported_extensions=frozenset({".onnx"}),
        source_kind="single-file",
        can_detect=detect_onnx_file,
        inspect=onnx_inspect,
    ))

    return registry
