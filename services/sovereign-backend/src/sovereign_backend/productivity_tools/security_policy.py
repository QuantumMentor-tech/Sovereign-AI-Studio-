"""
Shared hardened XML, ZIP-bomb, and sensitive-content policy helpers for Step 56.
"""
from __future__ import annotations

import io
import re
import xml.etree.ElementTree as ET
import zipfile

from sovereign_backend.productivity_tools.limits import MAX_XML_NESTING_DEPTH, MAX_ZIP_UNCOMPRESSED_BYTES


class ActiveContentBlockedError(PermissionError):
    """Raised when macros, external entities, OLE objects, or zip bombs are detected."""


_SENSITIVE_PATTERN = re.compile(
    r"(?:sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]+ PRIVATE KEY-----)",
)


def assert_safe_xml_bytes(xml_bytes: bytes, *, max_depth: int = MAX_XML_NESTING_DEPTH) -> ET.Element:
    upper = xml_bytes[:16384].upper()
    if b"<!DOCTYPE" in upper or b"<!ENTITY" in upper:
        raise ActiveContentBlockedError("XML DTD and external entity declarations (XXE) are prohibited.")
    if b"XINCLUDE" in upper or b"2001/XINCLUDE" in upper:
        raise ActiveContentBlockedError("XML XInclude is prohibited.")

    depth = 0
    root: ET.Element | None = None
    for event, elem in ET.iterparse(io.BytesIO(xml_bytes), events=("start", "end")):
        if event == "start":
            depth += 1
            if depth > max_depth:
                raise ActiveContentBlockedError(f"XML nesting depth exceeds limit of {max_depth}.")
            if root is None:
                root = elem
        else:
            depth -= 1
    if root is None:
        raise ValueError("Empty XML document.")
    return root


def assert_safe_zip_package(data: bytes) -> zipfile.ZipFile:
    try:
        zf = zipfile.ZipFile(io.BytesIO(data), "r")
    except zipfile.BadZipFile as exc:
        raise ValueError("Corrupt OOXML zip container.") from exc

    total_uncompressed = 0
    for info in zf.infolist():
        total_uncompressed += info.file_size
        if total_uncompressed > MAX_ZIP_UNCOMPRESSED_BYTES:
            zf.close()
            raise ActiveContentBlockedError("ZIP package exceeds uncompressed size limit (zip-bomb guard).")
        low = info.filename.lower()
        if "vbaproject.bin" in low or low.endswith(".bin") and "ole" in low:
            zf.close()
            raise ActiveContentBlockedError("Macro-enabled or embedded OLE binary packages are prohibited.")
        if "embeddings/" in low or "activex/" in low:
            zf.close()
            raise ActiveContentBlockedError("Embedded OLE/ActiveX objects are prohibited.")
    return zf


def scan_sensitive_content(text: str) -> list[str]:
    if _SENSITIVE_PATTERN.search(text):
        return ["potential_secret_or_key_detected"]
    return []
