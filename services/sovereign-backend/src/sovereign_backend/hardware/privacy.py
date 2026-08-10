"""
Hardware privacy enforcement — Step 31.
Scrubs any field that could identify the machine.
"""
from __future__ import annotations
import re
from typing import Any

__all__ = ["scrub_string", "assert_no_pii", "BLOCKED_FIELDS"]

# Fields that must never appear in hardware snapshots
BLOCKED_FIELDS = frozenset({
    "hostname", "username", "machine_guid", "serial", "uuid",
    "mac_address", "ip_address", "mount_path", "drive_letter",
    "data_directory", "environment", "bios_serial",
    "motherboard_serial", "disk_serial", "gpu_uuid",
})

# Patterns that suggest PII in string values
_PII_PATTERNS = [
    re.compile(r'[A-Fa-f0-9]{2}(?:[:\-][A-Fa-f0-9]{2}){5}'),   # MAC address
    re.compile(r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b'),            # IP address
    re.compile(r'[A-Z]:\\'),                                        # Drive letter
    re.compile(r'/home/[^/\s]+'),                                   # Unix home path
    re.compile(r'/Users/[^/\s]+'),                                  # macOS home path
    re.compile(r'C:\\Users\\[^\\]+'),                               # Windows user path
]

_MAX_STRING_LEN = 160
_CONTROL_CHARS = re.compile(r'[\x00-\x1f\x7f]')


def scrub_string(value: str | None, max_len: int = _MAX_STRING_LEN) -> str | None:
    """Remove control characters, truncate, return None for empty."""
    if value is None:
        return None
    value = _CONTROL_CHARS.sub("", str(value)).strip()
    if not value:
        return None
    return value[:max_len]


def check_for_pii_patterns(value: str) -> list[str]:
    """Return list of pattern names that matched. Empty = clean."""
    found = []
    for pattern in _PII_PATTERNS:
        if pattern.search(value):
            found.append(pattern.pattern[:30])
    return found


def assert_no_pii(snapshot_dict: dict[str, Any]) -> list[str]:
    """
    Walk snapshot dict and return list of privacy violations found.
    Empty list = clean.
    """
    violations: list[str] = []
    _walk(snapshot_dict, [], violations)
    return violations


def _walk(obj: Any, path: list[str], violations: list[str]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            lower_k = k.lower()
            if lower_k in BLOCKED_FIELDS:
                violations.append(f"Blocked field at path: {'.'.join(path + [k])}")
            _walk(v, path + [k], violations)
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            _walk(item, path + [str(i)], violations)
    elif isinstance(obj, str):
        pii = check_for_pii_patterns(obj)
        if pii:
            field_path = ".".join(path) if path else "(root)"
            violations.append(f"PII pattern at {field_path}: {pii}")
