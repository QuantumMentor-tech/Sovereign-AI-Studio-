"""
Attachment metadata review for Step 67 (never executes, attaches, or sends files).
"""
from __future__ import annotations

_DANGEROUS_EXTS = (".exe", ".bat", ".cmd", ".ps1", ".vbs", ".js", ".scr", ".dll", ".msi")


def review_attachments(
    attachment_references: list[str],
    body: str,
) -> list[str]:
    warnings: list[str] = []
    if "attach" in body.lower() and not attachment_references:
        warnings.append("Body mentions an attachment, but no attachment reference is listed.")
    for ref in attachment_references:
        lower = ref.lower().strip()
        if any(lower.endswith(ext) for ext in _DANGEROUS_EXTS):
            warnings.append(f"Potentially dangerous attachment reference blocked: {ref}")
    return warnings
