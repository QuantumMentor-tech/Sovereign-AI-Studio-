"""
Ingestion coordinator orchestrating bounded parsing, normalization, section/table
extraction, cancellation checks, and immutable revision activation.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.knowledge.ingestion.cancellation import IngestionCancelledError
from sovereign_backend.knowledge.ingestion.parser_registry import parse_source_bytes
from sovereign_backend.knowledge.ingestion.section_extraction import extract_sections
from sovereign_backend.knowledge.ingestion.table_extraction import extract_tables
from sovereign_backend.knowledge.models import NORMALIZATION_VERSION
from sovereign_backend.knowledge.source_digests import compute_normalized_text_digest
from sovereign_backend.knowledge.source_validation import validate_source_bytes


def execute_ingestion_pipeline(
    *,
    safe_name: str,
    fmt: str,
    raw_bytes: bytes,
    cancel_check: Any = None,
) -> dict[str, Any]:
    if cancel_check and cancel_check():
        raise IngestionCancelledError("Cancelled before validation.")

    val = validate_source_bytes(safe_name=safe_name, detected_format=fmt, raw_bytes=raw_bytes)
    if not val["valid"]:
        raise PermissionError("; ".join(val["errors"]))

    if cancel_check and cancel_check():
        raise IngestionCancelledError("Cancelled before parsing.")

    parsed = parse_source_bytes(safe_name=safe_name, fmt=fmt, raw_bytes=raw_bytes)

    if cancel_check and cancel_check():
        raise IngestionCancelledError("Cancelled before extraction.")

    sections = extract_sections(parsed)
    tables = extract_tables(parsed)

    total_chars = sum(s["character_count"] for s in sections)
    combined_norm = "\n".join(s["normalized_text"] for s in sections)
    norm_digest = compute_normalized_text_digest(combined_norm)

    return {
        "title": parsed.title,
        "format": fmt,
        "author": parsed.author,
        "language": parsed.language,
        "page_count": parsed.page_count,
        "worksheet_count": parsed.worksheet_count,
        "sections": sections,
        "tables": tables,
        "total_chars": total_chars,
        "normalized_digest": norm_digest,
        "normalization_version": NORMALIZATION_VERSION,
        "warnings": parsed.warnings + val["warnings"],
        "has_credentials": val["has_credentials"],
    }
