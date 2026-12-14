"""
Honest, parser-backed format capability registry for Step 56.
"""
from __future__ import annotations

from sovereign_backend.productivity_tools.limits import PRODUCTIVITY_POLICY_VERSION
from sovereign_backend.productivity_tools.models import FormatCapabilityRecord

_REGISTRY: dict[str, FormatCapabilityRecord] = {
    "txt": FormatCapabilityRecord("txt", "document", "available", "stdlib-utf8", True, True, PRODUCTIVITY_POLICY_VERSION),
    "md": FormatCapabilityRecord("md", "document", "available", "stdlib-markdown", True, True, PRODUCTIVITY_POLICY_VERSION),
    "html": FormatCapabilityRecord("html", "document", "read-only", "stdlib-html-parser", True, False, PRODUCTIVITY_POLICY_VERSION),
    "docx": FormatCapabilityRecord("docx", "document", "read-only", "stdlib-zip-hardened-xml", True, False, PRODUCTIVITY_POLICY_VERSION),
    "pdf": FormatCapabilityRecord("pdf", "document", "metadata-only", "stdlib-pdf-header-scanner", True, False, PRODUCTIVITY_POLICY_VERSION),
    "csv": FormatCapabilityRecord("csv", "spreadsheet", "available", "stdlib-csv", True, True, PRODUCTIVITY_POLICY_VERSION),
    "tsv": FormatCapabilityRecord("tsv", "spreadsheet", "available", "stdlib-csv-tsv", True, True, PRODUCTIVITY_POLICY_VERSION),
    "xlsx": FormatCapabilityRecord("xlsx", "spreadsheet", "read-only", "stdlib-zip-hardened-xml", True, False, PRODUCTIVITY_POLICY_VERSION),
    "json": FormatCapabilityRecord("json", "data", "available", "stdlib-json", True, True, PRODUCTIVITY_POLICY_VERSION),
    "jsonl": FormatCapabilityRecord("jsonl", "data", "available", "stdlib-jsonl", True, True, PRODUCTIVITY_POLICY_VERSION),
    "xml": FormatCapabilityRecord("xml", "data", "read-only", "hardened-stdlib-xml", True, False, PRODUCTIVITY_POLICY_VERSION),
    "eml": FormatCapabilityRecord("eml", "email", "available", "stdlib-email-policy", True, True, PRODUCTIVITY_POLICY_VERSION),
    "msg": FormatCapabilityRecord("msg", "email", "unavailable", "none", False, False, PRODUCTIVITY_POLICY_VERSION),
}


def list_format_capabilities() -> list[FormatCapabilityRecord]:
    return list(_REGISTRY.values())


def get_format_capability(format_id: str) -> FormatCapabilityRecord | None:
    return _REGISTRY.get(format_id.lower().lstrip("."))
