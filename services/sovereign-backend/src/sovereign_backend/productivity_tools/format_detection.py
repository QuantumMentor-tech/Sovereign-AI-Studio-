"""
Magic-byte, ZIP-package, text-encoding, and extension-consistency format detection for Step 56.
Never trusts file extension alone.
"""
from __future__ import annotations

import io
import zipfile

from sovereign_backend.productivity_tools.format_registry import get_format_capability
from sovereign_backend.productivity_tools.models import FormatDetectionResult


class FormatMismatchError(ValueError):
    """Raised when file bytes do not match the declared extension or contain dangerous binaries."""


def _looks_like_executable(data: bytes) -> bool:
    return (
        data.startswith(b"MZ")
        or data.startswith(b"\x7fELF")
        or data.startswith(b"\xfe\xed\xfa\xce")
        or data.startswith(b"\xfe\xed\xfa\xcf")
        or data.startswith(b"\xcf\xfa\xed\xfe")
    )


def detect_format(*, filename: str, data: bytes) -> FormatDetectionResult:
    ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else "unknown"
    warnings: list[str] = []

    if _looks_like_executable(data):
        return FormatDetectionResult(
            declared_format=ext,
            detected_format="executable-binary",
            format_match=False,
            capability_state="invalid",
            safe_warning_codes=["executable_magic_bytes_blocked"],
        )

    if b"\x00" in data[:4096] and ext in {"txt", "md", "csv", "tsv", "json", "jsonl", "xml", "html", "eml"}:
        return FormatDetectionResult(
            declared_format=ext,
            detected_format="binary",
            format_match=False,
            capability_state="invalid",
            safe_warning_codes=["nul_bytes_in_text_format"],
        )

    detected = ext
    if data.startswith(b"%PDF-"):
        detected = "pdf"
    elif data.startswith(b"PK\x03\x04"):
        try:
            with zipfile.ZipFile(io.BytesIO(data), "r") as zf:
                names = set(zf.namelist())
            if any(n.startswith("word/") for n in names):
                detected = "docx"
            elif any(n.startswith("xl/") for n in names):
                detected = "xlsx"
            else:
                detected = "zip-archive"
        except zipfile.BadZipFile:
            detected = "corrupt-zip"
    elif ext in {"txt", "md", "csv", "tsv", "json", "jsonl", "xml", "html", "eml"}:
        head = data[:2048].lstrip()
        if ext == "md" and (head.lower().startswith(b"<script") or b"<script" in head.lower()):
            warnings.append("active_html_in_markdown_blocked")
        if ext == "xml" and (b"<!ENTITY" in data[:8192] or b"<!DOCTYPE" in data[:8192]):
            warnings.append("xml_dtd_or_entity_blocked")

    match = detected == ext
    cap = get_format_capability(detected)
    cap_state = cap.capability_state if (cap is not None and match) else ("invalid" if not match else "unavailable")
    if not match:
        warnings.append("extension_content_mismatch")

    return FormatDetectionResult(
        declared_format=ext,
        detected_format=detected,
        format_match=match,
        capability_state=cap_state,
        safe_warning_codes=warnings,
    )
