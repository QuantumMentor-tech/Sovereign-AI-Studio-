"""
Hardware normalization helpers — Step 31.
Converts raw probe data into safe normalized values.
"""
from __future__ import annotations
import re
from typing import Optional

from sovereign_backend.hardware.models import (
    ResourceTier, ConfidenceLevel, ComputeBackendHint,
)
from sovereign_backend.hardware.privacy import scrub_string

__all__ = [
    "normalize_architecture", "normalize_cpu_vendor",
    "classify_resource_tier", "normalize_memory_bytes",
    "normalize_instruction_hints", "synthesize_device_id",
    "normalize_vendor_name", "safe_int", "safe_float",
]

_ARCH_MAP: dict[str, str] = {
    "amd64": "x86_64",
    "x86_64": "x86_64",
    "x64": "x86_64",
    "i386": "x86",
    "i686": "x86",
    "x86": "x86",
    "arm64": "arm64",
    "aarch64": "arm64",
    "armv7l": "arm32",
    "arm": "arm32",
    "ppc64le": "ppc64le",
    "s390x": "s390x",
}

_APPROVED_INSTRUCTION_HINTS = frozenset({
    "sse4_2", "avx", "avx2", "avx512", "neon",
})

_VENDOR_HINTS = {
    "genuineintel": "Intel",
    "authenticamd": "AMD",
    "apple": "Apple",
    "arm": "ARM",
    "qualcomm": "Qualcomm",
    "ibm": "IBM",
}


def normalize_architecture(raw: str | None) -> str:
    if not raw:
        return "unknown"
    cleaned = raw.strip().lower()
    return _ARCH_MAP.get(cleaned, cleaned[:32])


def normalize_cpu_vendor(raw: str | None) -> str | None:
    if not raw:
        return None
    cleaned = raw.strip().lower().replace(" ", "")
    for key, name in _VENDOR_HINTS.items():
        if key in cleaned:
            return name
    # Return sanitized raw value if recognizable
    scrubbed = scrub_string(raw)
    if scrubbed and len(scrubbed) <= 32:
        return scrubbed
    return None


def normalize_instruction_hints(raw_flags: list[str]) -> list[str]:
    """Return only approved instruction hints found in raw flags."""
    lower_flags = {f.lower().replace("_", "").replace(".", "") for f in raw_flags}
    result = []
    # Check for each approved hint
    hint_check = {
        "sse4_2": ("sse42", "sse4_2"),
        "avx": ("avx",),
        "avx2": ("avx2",),
        "avx512": ("avx512f", "avx512", "avx512bw"),
        "neon": ("neon",),
    }
    for hint, patterns in hint_check.items():
        if any(p in lower_flags for p in patterns):
            result.append(hint)
    return result


def classify_resource_tier(total_bytes: int | None) -> ResourceTier:
    """Classify advisory resource tier from total memory."""
    if total_bytes is None:
        return "unknown"
    gib = total_bytes / (1024 ** 3)
    if gib < 8:
        return "constrained"
    elif gib < 16:
        return "standard"
    elif gib < 32:
        return "capable"
    else:
        return "high-capacity"


def normalize_memory_bytes(value: int | None, max_plausible: int = 2 ** 40) -> int | None:
    """Validate memory value: non-negative, plausible upper bound."""
    if value is None:
        return None
    v = int(value)
    if v < 0:
        return None
    if v > max_plausible:
        return None
    return v


def synthesize_device_id(kind: str, index: int) -> str:
    """Create a session-local synthetic device ID. Never uses hardware UUID."""
    safe_kind = re.sub(r'[^a-z]', '', kind.lower())[:16] or "device"
    return f"{safe_kind}-{index}"


def normalize_vendor_name(raw: str | None) -> str | None:
    if not raw:
        return None
    scrubbed = scrub_string(raw)
    if not scrubbed:
        return None
    return scrubbed[:64]


def safe_int(value: object, default: int | None = None) -> int | None:
    try:
        v = int(str(value).strip())
        return v if v >= 0 else default
    except (ValueError, TypeError):
        return default


def safe_float(value: object, default: float | None = None) -> float | None:
    try:
        v = float(str(value).strip())
        return v if v >= 0 else default
    except (ValueError, TypeError):
        return default
