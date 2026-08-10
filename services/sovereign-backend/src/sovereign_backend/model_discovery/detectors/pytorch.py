"""
PyTorch checkpoint detector — Step 32.
NEVER calls torch.load. NEVER unpickles. Extension + size + neighbors only.
"""
from __future__ import annotations
from pathlib import Path
from typing import Optional

__all__ = ["detect_pytorch_file", "PyTorchResult"]

_PT_EXTENSIONS = frozenset({".pt", ".pth", ".bin"})
# .bin is ambiguous — only classified as pytorch if no Transformers config nearby
_PT_ONLY_EXTENSIONS = frozenset({".pt", ".pth"})


class PyTorchResult:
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


def detect_pytorch_file(path: Path) -> bool:
    """
    Detect a PyTorch checkpoint by extension.
    .bin files are only classified as pytorch when no config.json exists nearby.
    NEVER unpickles.
    """
    ext = path.suffix.lower()
    if ext in _PT_ONLY_EXTENSIONS:
        return True
    if ext == ".bin":
        # If parent has config.json → part of Transformers package
        parent = path.parent
        if (parent / "config.json").exists():
            return False
        return True
    return False


def inspect_pytorch_file(path: Path) -> PyTorchResult:
    """
    Inspect a PyTorch file safely — size and filename only.
    NEVER calls torch.load. NEVER unpickles.
    """
    try:
        size = path.stat().st_size
        return PyTorchResult(
            valid=True,
            size_bytes=size,
            metadata_confidence="inferred",
            warnings=["PyTorch checkpoint: metadata inferred from filename and size only. "
                      "Weight inspection requires torch.load which is not used in Step 32."],
        )
    except OSError as exc:
        return PyTorchResult(valid=False, warnings=[f"IO error: {type(exc).__name__}"])
