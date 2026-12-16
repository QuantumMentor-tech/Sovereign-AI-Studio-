"""
Strict float32 vector validation, L2 normalization, and little-endian binary serialization
for Step 62 (never uses pickle or unsafe deserialization).
"""
from __future__ import annotations

import hashlib
import math
import struct


class VectorValidationError(ValueError):
    """Raised when a vector has NaN, Inf, zero norm, wrong dimension, or corrupt bytes."""


def validate_and_normalize_vector(
    vec: list[float],
    *,
    expected_dim: int,
    normalize: bool = True,
) -> list[float]:
    if len(vec) != expected_dim:
        raise VectorValidationError(f"Expected vector dimension {expected_dim}, got {len(vec)}.")
    cleaned: list[float] = []
    sq_sum = 0.0
    for val in vec:
        f = float(val)
        if math.isnan(f) or math.isinf(f):
            raise VectorValidationError("Vector contains NaN or Infinity.")
        cleaned.append(f)
        sq_sum += f * f
    norm = math.sqrt(sq_sum)
    if norm <= 1e-12:
        raise VectorValidationError("Zero-norm vector is rejected from active index.")
    if normalize:
        return [v / norm for v in cleaned]
    return cleaned


def serialize_float32_vector(vec: list[float]) -> tuple[bytes, str]:
    blob = struct.pack(f"<{len(vec)}f", *vec)
    return blob, hashlib.sha256(blob).hexdigest()


def deserialize_float32_vector(blob: bytes, expected_dim: int, expected_checksum: str | None = None) -> list[float]:
    expected_bytes = expected_dim * 4
    if len(blob) != expected_bytes:
        raise VectorValidationError(f"Corrupt vector blob: expected {expected_bytes} bytes, got {len(blob)}.")
    if expected_checksum is not None:
        actual = hashlib.sha256(blob).hexdigest()
        if actual != expected_checksum:
            raise VectorValidationError("Vector checksum mismatch (corrupted vector data).")
    vec = list(struct.unpack(f"<{expected_dim}f", blob))
    for v in vec:
        if math.isnan(v) or math.isinf(v):
            raise VectorValidationError("Stored vector contains NaN or Infinity.")
    return vec
