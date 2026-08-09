"""
Registry common definitions — Step 28.
Shared constants, validation helpers, availability states.
"""
from __future__ import annotations
import re
from typing import Literal

__all__ = [
    "SourceMode", "AvailabilityState", "RegistryStatus",
    "SOURCE_MODES", "AVAILABILITY_STATES", "REGISTRY_STATUSES",
    "MODEL_FORMATS", "DATASET_FORMATS", "ARTIFACT_TYPES",
    "DENIED_EXTENSIONS",
    "validate_name", "validate_description", "validate_optional_short",
]

SourceMode = Literal["metadata-only", "local-file"]
AvailabilityState = Literal["available", "missing", "unknown"]
RegistryStatus = Literal["active", "archived"]

SOURCE_MODES: frozenset[str] = frozenset({"metadata-only", "local-file"})
AVAILABILITY_STATES: frozenset[str] = frozenset({"available", "missing", "unknown"})
REGISTRY_STATUSES: frozenset[str] = frozenset({"active", "archived"})

MODEL_FORMATS: frozenset[str] = frozenset({"gguf", "safetensors", "pytorch", "onnx", "other"})
DATASET_FORMATS: frozenset[str] = frozenset({"jsonl", "json", "csv", "parquet", "text", "other"})
ARTIFACT_TYPES: frozenset[str] = frozenset({"document", "image", "archive", "configuration", "report", "other"})

DENIED_EXTENSIONS: frozenset[str] = frozenset({
    ".exe", ".dll", ".msi", ".com", ".scr", ".bat", ".cmd",
    ".ps1", ".sh", ".app", ".dmg", ".pkg", ".deb", ".rpm", ".jar",
})

_CONTROL_RE = re.compile(r"[\x00-\x1f\x7f]")
_MIME_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9!#$&\-^_]*(?:/[a-zA-Z0-9][a-zA-Z0-9!#$&\-^_.+]*)?$")


def validate_name(v: str) -> str:
    v = v.strip()
    if not v:
        raise ValueError("name is required")
    if len(v) > 160:
        raise ValueError("name must be at most 160 characters")
    if _CONTROL_RE.search(v):
        raise ValueError("name must not contain control characters")
    if "\n" in v or "\r" in v:
        raise ValueError("name must not contain newlines")
    return v


def validate_description(v: str | None) -> str | None:
    if v is None:
        return None
    v = v.strip()
    if not v:
        return None
    if len(v) > 4000:
        raise ValueError("description must be at most 4000 characters")
    return v


def validate_optional_short(v: str | None, field: str, max_len: int = 120) -> str | None:
    if v is None:
        return None
    v = v.strip()
    if not v:
        return None
    if len(v) > max_len:
        raise ValueError(f"{field} must be at most {max_len} characters")
    if _CONTROL_RE.search(v):
        raise ValueError(f"{field} must not contain control characters")
    return v
