"""
Unified Tool Protocol version and semantic versioning helpers for Step 51.
"""
from __future__ import annotations

import re

TOOL_PROTOCOL_VERSION = "1.0"

_SEMVER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)$")
_PROTO_RE = re.compile(r"^(\d+)\.(\d+)$")


class ProtocolVersionError(ValueError):
    """Raised when tool protocol version or semantic version is invalid or incompatible."""


def parse_semver(version: str) -> tuple[int, int, int]:
    m = _SEMVER_RE.match(version or "")
    if not m:
        raise ProtocolVersionError(f"Invalid semantic version '{version}'. Expected major.minor.patch.")
    return int(m.group(1)), int(m.group(2)), int(m.group(3))


def parse_protocol_version(version: str) -> tuple[int, int]:
    m = _PROTO_RE.match(version or "")
    if not m:
        raise ProtocolVersionError(f"Invalid tool_protocol_version '{version}'. Expected major.minor.")
    return int(m.group(1)), int(m.group(2))


def check_protocol_compatibility(declared_version: str) -> None:
    if not declared_version:
        raise ProtocolVersionError("Missing tool_protocol_version.")
    dec_major, _dec_minor = parse_protocol_version(declared_version)
    cur_major, _cur_minor = parse_protocol_version(TOOL_PROTOCOL_VERSION)
    if dec_major != cur_major:
        raise ProtocolVersionError(
            f"Unsupported tool_protocol_version '{declared_version}' (expected major {cur_major})."
        )
