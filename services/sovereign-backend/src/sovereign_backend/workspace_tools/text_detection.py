"""
UTF-8 text validation, binary-file detection, and SHA-256 revision digest for Step 52.
"""
from __future__ import annotations

import hashlib


class BinaryFileError(ValueError):
    """Raised when a file is binary or invalid UTF-8."""


def compute_bytes_digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def is_binary_bytes(data: bytes) -> bool:
    if b"\x00" in data:
        return True
    try:
        data.decode("utf-8")
    except UnicodeDecodeError:
        return True
    return False


def decode_utf8_text(data: bytes) -> str:
    if b"\x00" in data:
        raise BinaryFileError("NUL bytes detected; binary files cannot be read as text.")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise BinaryFileError("File is not valid UTF-8 text.") from exc
