"""
Custom Git clean/smudge/process filter detection for Step 54.
"""
from __future__ import annotations

import re
from pathlib import Path

_ATTR_FILTER_RE = re.compile(r"\bfilter=\S+", re.IGNORECASE)
_CFG_FILTER_RE = re.compile(r"^\s*\[filter\s+\"", re.IGNORECASE | re.MULTILINE)


class CustomFilterBlockedError(PermissionError):
    """Raised when custom Git clean/smudge filters are detected."""


def assert_no_custom_filters(repo_path: Path) -> None:
    attrs = repo_path / ".gitattributes"
    if attrs.exists() and attrs.is_file():
        text = attrs.read_text(encoding="utf-8", errors="ignore")
        if _ATTR_FILTER_RE.search(text):
            raise CustomFilterBlockedError(
                "Custom Git filter= attribute detected in .gitattributes; mutating Git operation blocked."
            )

    cfg = repo_path / ".git" / "config"
    if cfg.exists() and cfg.is_file():
        text = cfg.read_text(encoding="utf-8", errors="ignore")
        if _CFG_FILTER_RE.search(text):
            raise CustomFilterBlockedError(
                "Custom [filter] section detected in .git/config; mutating Git operation blocked."
            )
