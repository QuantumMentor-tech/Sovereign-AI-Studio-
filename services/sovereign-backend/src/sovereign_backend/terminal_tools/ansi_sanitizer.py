"""
ANSI control sequence sanitization for Step 53 terminal output.
Blocks OSC, clipboard, title, hyperlink, DCS, cursor-position, and screen-clearing escapes.
"""
from __future__ import annotations

import re

_OSC_RE = re.compile(r"\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")
_DCS_RE = re.compile(r"\x1bP.*?\x1b\\", re.DOTALL)
_CSI_RE = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
_CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def sanitize_terminal_text(raw: str) -> str:
    cleaned = _OSC_RE.sub("", raw)
    cleaned = _DCS_RE.sub("", cleaned)
    cleaned = _CSI_RE.sub("", cleaned)
    cleaned = _CTRL_RE.sub("", cleaned)
    return cleaned
