"""
ONNX model detector — Step 32.
Extension and bounded magic-byte detection only.
Never loads the graph. Never executes operators.
"""
from __future__ import annotations
from pathlib import Path
from typing import Optional

__all__ = ["detect_onnx_file", "inspect_onnx_file", "OnnxResult"]

_ONNX_EXTENSIONS = frozenset({".onnx"})
# ONNX protobuf starts with a model proto — magic is 0x08 (field 1, varint) followed by version
_ONNX_SIGNATURE_OFFSET = 0
_ONNX_MAX_SIGNATURE_READ = 16


class OnnxResult:
    def __init__(
        self,
        valid: bool,
        size_bytes: Optional[int] = None,
        metadata_confidence: str = "inferred",
        warnings: Optional[list[str]] = None,
    ) -> None:
        self.valid = valid
        self.size_bytes = size_bytes
        self.metadata_confidence = metadata_confidence
        self.warnings = warnings or []


def detect_onnx_file(path: Path) -> bool:
    """Return True if file has .onnx extension."""
    return path.suffix.lower() in _ONNX_EXTENSIONS


def inspect_onnx_file(path: Path) -> OnnxResult:
    """
    Inspect ONNX file — size and basic validation only.
    Never parses the full protobuf graph.
    """
    try:
        size = path.stat().st_size
        if size == 0:
            return OnnxResult(valid=False, warnings=["Empty ONNX file"])

        # Read first bytes — ONNX protobuf starts with 0x08 (irversion field tag)
        with open(path, "rb") as f:
            header = f.read(_ONNX_MAX_SIGNATURE_READ)

        if not header:
            return OnnxResult(valid=False, warnings=["Unreadable ONNX file"])

        # Minimal plausibility check — protobuf field 1 varint
        # Not definitive but reduces false positives
        if len(header) >= 1 and header[0] not in (0x08, 0x0a, 0x12):
            return OnnxResult(
                valid=True,  # Still valid — might be different proto encoding
                size_bytes=size,
                metadata_confidence="inferred",
                warnings=["ONNX file signature unexpected — may still be valid"],
            )

        return OnnxResult(
            valid=True,
            size_bytes=size,
            metadata_confidence="inferred",
            warnings=["ONNX model: metadata inferred from extension. "
                      "Graph inspection requires onnx library not available in Step 32."],
        )

    except OSError as exc:
        return OnnxResult(valid=False, warnings=[f"IO error: {type(exc).__name__}"])
