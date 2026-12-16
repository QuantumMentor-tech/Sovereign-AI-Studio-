"""
SHA-256 source and normalized content digest helpers for Step 61.
"""
from __future__ import annotations

import hashlib


def compute_bytes_digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compute_normalized_text_digest(text: str) -> str:
    canonical = (text or "").replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()
