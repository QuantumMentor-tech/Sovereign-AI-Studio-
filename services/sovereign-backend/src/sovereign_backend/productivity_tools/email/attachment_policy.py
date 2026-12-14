"""
Attachment metadata classification and dangerous-attachment blocking for Step 56.
Never opens, executes, or extracts dangerous attachments.
"""
from __future__ import annotations

from typing import Any

DANGEROUS_EXTENSIONS: frozenset[str] = frozenset({
    "exe", "dll", "bat", "cmd", "ps1", "vbs", "vbe", "js", "jse", "wsf",
    "wsh", "msi", "scr", "com", "pif", "cpl", "hta", "jar", "docm", "xlsm",
    "pptm", "dotm", "xltm", "iso", "img", "lnk", "reg",
})


def classify_attachment_metadata(
    *,
    attachment_id: str,
    raw_filename: str,
    declared_content_type: str,
    size_bytes: int,
    inline: bool,
    content_id_present: bool,
) -> dict[str, Any]:
    safe_name = raw_filename.replace("\\", "/").split("/")[-1].strip()[:200] or "unnamed_attachment"
    parts = safe_name.lower().split(".")
    ext = parts[-1] if len(parts) > 1 else ""
    has_double_ext = len(parts) >= 3 and parts[-1] in DANGEROUS_EXTENSIONS

    risk_state = "safe-metadata"
    extractable = False
    if ext in DANGEROUS_EXTENSIONS or has_double_ext:
        risk_state = "blocked-dangerous"
    elif ext in {"zip", "tar", "gz", "7z", "rar"}:
        risk_state = "blocked-archive"
    elif ext in {"txt", "md", "csv", "json"} and size_bytes <= 5 * 1024 * 1024:
        risk_state = "reviewable-text"
        extractable = True

    return {
        "attachment_id": attachment_id,
        "safe_filename": safe_name,
        "declared_content_type": declared_content_type[:120],
        "size_bytes": size_bytes,
        "inline": inline,
        "content_id_present": content_id_present,
        "risk_state": risk_state,
        "extractable": extractable,
    }
