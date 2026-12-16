"""
Source boundary, format capability, active-content blocking, and sensitivity checks for Step 61.
"""
from __future__ import annotations

import io
import os
import re
import zipfile
from typing import Any

from sovereign_backend.knowledge.models import (
    MAX_SOURCE_BYTES,
    MAX_ZIP_ENTRIES,
    MAX_ZIP_UNCOMPRESSED_BYTES,
    PROHIBITED_SOURCE_TYPES,
    SOURCE_TYPES,
    SUPPORTED_FORMATS,
)
from sovereign_backend.memory.sensitivity import scan_memory_text

_PDF_ACTIVE_TOKENS = (b"/JS", b"/JavaScript", b"/Launch", b"/EmbeddedFiles", b"/RichMedia", b"/Encrypt")
_XML_DANGEROUS_RE = re.compile(r"<!(?:DOCTYPE|ENTITY)\b", re.IGNORECASE)
_MACRO_EXT_RE = re.compile(r"\.(?:docm|xlsm|pptm|dotm|xltm|exe|bat|cmd|ps1|sh|vbs|js)$", re.IGNORECASE)


class SourceValidationError(PermissionError):
    """Raised when a source violates Step 61 security or format boundaries."""


def validate_source_type(source_type: str) -> str:
    clean = (source_type or "").strip().lower()
    if clean in PROHIBITED_SOURCE_TYPES:
        raise SourceValidationError(f"Source type '{clean}' is strictly prohibited in Step 61.")
    if clean not in SOURCE_TYPES:
        raise ValueError(f"Unsupported source_type '{clean}'.")
    return clean


def detect_format(safe_name: str, declared_format: str | None = None) -> str:
    if _MACRO_EXT_RE.search(safe_name or ""):
        raise SourceValidationError(f"Active/executable file extension is blocked: '{safe_name}'.")
    ext = os.path.splitext(safe_name or "")[1].lstrip(".").lower()
    fmt = (declared_format or ext).strip().lower()
    if fmt == "markdown":
        fmt = "md"
    if fmt not in SUPPORTED_FORMATS:
        raise ValueError(f"Unsupported format '{fmt}'.")
    return fmt


def validate_source_bytes(
    *,
    safe_name: str,
    detected_format: str,
    raw_bytes: bytes,
) -> dict[str, Any]:
    size_bytes = len(raw_bytes)
    warnings: list[str] = []
    errors: list[str] = []
    active_content_blocked = False
    has_credentials = False

    if size_bytes > MAX_SOURCE_BYTES:
        errors.append(f"Source size {size_bytes} exceeds 50 MiB limit ({MAX_SOURCE_BYTES}).")

    if detected_format in {"docx", "xlsx"}:
        try:
            with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
                infos = zf.infolist()
                if len(infos) > MAX_ZIP_ENTRIES:
                    active_content_blocked = True
                    errors.append("Archive entry count exceeds safe limit (possible zip bomb).")
                total_uncompressed = sum(i.file_size for i in infos)
                if total_uncompressed > MAX_ZIP_UNCOMPRESSED_BYTES:
                    active_content_blocked = True
                    errors.append("Uncompressed archive size exceeds safe limit (possible zip bomb).")
                for info in infos:
                    lname = info.filename.lower()
                    if "vbaproject.bin" in lname or lname.endswith(".bin") or "oleobject" in lname:
                        active_content_blocked = True
                        errors.append(f"Macro or embedded OLE object blocked: '{info.filename}'.")
                        break
                    if lname.endswith(".rels"):
                        rel_bytes = zf.read(info.filename)
                        if b'TargetMode="External"' in rel_bytes or b"TargetMode='External'" in rel_bytes:
                            active_content_blocked = True
                            errors.append("External package relationships are blocked.")
                            break
        except zipfile.BadZipFile:
            errors.append(f"Invalid OOXML archive for format '{detected_format}'.")

    elif detected_format == "pdf":
        for tok in _PDF_ACTIVE_TOKENS:
            if tok in raw_bytes:
                active_content_blocked = True
                errors.append(f"PDF active content or encryption blocked ({tok.decode('ascii')}).")
                break

    elif detected_format == "xml":
        sample = raw_bytes[:16384].decode("utf-8", errors="replace")
        if _XML_DANGEROUS_RE.search(sample):
            active_content_blocked = True
            errors.append("XML DOCTYPE/ENTITY declarations are blocked (XXE protection).")

    if detected_format in {"txt", "md", "html", "csv", "tsv", "json", "jsonl", "xml", "eml"}:
        text_preview = raw_bytes[:65536].decode("utf-8", errors="replace")
        _, reasons = scan_memory_text(text_preview)
        if "credential_like_content_blocked" in reasons:
            has_credentials = True
            warnings.append("Credential-like content detected; external transfer disabled.")

    return {
        "valid": len(errors) == 0,
        "active_content_blocked": active_content_blocked,
        "has_credentials": has_credentials,
        "warnings": warnings,
        "errors": errors,
    }
