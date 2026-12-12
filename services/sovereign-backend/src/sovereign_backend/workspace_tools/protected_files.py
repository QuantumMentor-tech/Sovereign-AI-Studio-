"""
Protected secret-file and internal-namespace policy for Step 52.
"""
from __future__ import annotations

import fnmatch
import re

PROTECTED_EXACT_NAMES: frozenset[str] = frozenset({
    ".env",
    "id_rsa",
    "id_ed25519",
    "authorized_keys",
    "known_hosts",
    ".npmrc",
    ".pypirc",
    ".netrc",
})

PROTECTED_GLOB_PATTERNS: tuple[str, ...] = (
    ".env.*",
    "*.pem",
    "*.key",
    "*.p12",
    "*.pfx",
)

PROTECTED_PATH_PREFIXES: tuple[str, ...] = (
    ".git",
    ".sovereign-internal",
    ".aws",
    ".docker",
)

_SECRET_CONTENT_RE = re.compile(
    r"(-----BEGIN [A-Z ]*PRIVATE KEY-----|sk-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z\-_]{20,})",
)


def is_protected_relative_path(relative_path: str) -> bool:
    norm = relative_path.replace("\\", "/").strip("/")
    if not norm:
        return False
    parts = norm.split("/")
    for part in parts:
        lp = part.lower()
        if lp in PROTECTED_EXACT_NAMES:
            return True
        for pat in PROTECTED_GLOB_PATTERNS:
            if fnmatch.fnmatch(lp, pat):
                return True
    first = parts[0].lower()
    for prefix in PROTECTED_PATH_PREFIXES:
        if first == prefix:
            return True
    if ".aws/credentials" in norm.lower() or ".aws/config" in norm.lower():
        return True
    return False


def contains_secret_signature(text: str) -> bool:
    return bool(_SECRET_CONTENT_RE.search(text))
