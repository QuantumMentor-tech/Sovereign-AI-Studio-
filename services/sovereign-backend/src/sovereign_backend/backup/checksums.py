"""
Checksum helpers — Step 30.
SHA-256. Streaming for large files. Bounded reads for archive entries.
"""
from __future__ import annotations
import hashlib
from pathlib import Path

__all__ = [
    "sha256_file", "sha256_bytes", "short_checksum",
    "CHECKSUM_SHORT_LENGTH", "ChecksumError",
]

CHECKSUM_SHORT_LENGTH = 16
_READ_CHUNK = 64 * 1024  # 64 KiB


class ChecksumError(ValueError):
    def __init__(self, code: str, message: str) -> None:
        super().__init__(code)
        self.code = code
        self.safe_message = message


def sha256_file(path: Path) -> str:
    """Compute SHA-256 of a file. Streaming — safe for large files."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(_READ_CHUNK)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def short_checksum(checksum: str) -> str:
    return checksum[:CHECKSUM_SHORT_LENGTH]


def verify_file_checksum(path: Path, expected: str) -> None:
    """Verify file checksum. Raises ChecksumError on mismatch."""
    actual = sha256_file(path)
    if actual != expected:
        raise ChecksumError(
            "backup_checksum_mismatch",
            f"Checksum mismatch — file may be corrupted.",
        )


def verify_bytes_checksum(data: bytes, expected: str) -> None:
    """Verify bytes checksum. Raises ChecksumError on mismatch."""
    actual = sha256_bytes(data)
    if actual != expected:
        raise ChecksumError(
            "export_checksum_mismatch",
            "Data checksum mismatch — archive entry may be corrupted.",
        )
