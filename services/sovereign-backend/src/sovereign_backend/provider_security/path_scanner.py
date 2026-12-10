"""
Local filesystem path scanner & redactor (Step 43).
Detects Windows drive paths, UNC paths, macOS /Users/... and Linux /home/... paths
before outbound external requests.
"""
from __future__ import annotations

import re
from typing import Iterable

from sovereign_backend.provider_security.models import PathFinding

_LOCAL_PATH_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(?<![A-Za-z0-9])[A-Za-z]:\\[^\s\"'<>|]+"),
    re.compile(r"\\\\[A-Za-z0-9._-]+\\[^\s\"'<>|]+"),
    re.compile(r"(?<![A-Za-z0-9:/])/(?:Users|home|var|etc|opt|srv|root)/[^\s\"'<>|]+"),
]


def scan_texts_for_local_paths(segments: Iterable[tuple[str, str]]) -> list[PathFinding]:
    findings: list[PathFinding] = []
    for location, text in segments:
        if not text:
            continue
        for pattern in _LOCAL_PATH_PATTERNS:
            for match in pattern.finditer(text):
                findings.append(
                    PathFinding(
                        location=location,
                        redacted_placeholder="[REDACTED_LOCAL_PATH]",
                    )
                )
                if len(findings) >= 20:
                    return findings
    return findings


def redact_local_paths(text: str) -> str:
    result = text
    for pattern in _LOCAL_PATH_PATTERNS:
        result = pattern.sub("[REDACTED_LOCAL_PATH]", result)
    return result
