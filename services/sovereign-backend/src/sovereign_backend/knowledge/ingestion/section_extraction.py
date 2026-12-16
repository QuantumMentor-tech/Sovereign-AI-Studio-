"""
Structural section extraction for Step 61 (max 64 KiB per section, deterministic split).
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.knowledge.ingestion.models import ParsedDocument
from sovereign_backend.knowledge.ingestion.normalization import normalize_text
from sovereign_backend.knowledge.models import MAX_SECTIONS_PER_SOURCE, MAX_SECTION_BYTES, SECTION_TYPES
from sovereign_backend.knowledge.source_digests import compute_normalized_text_digest


def extract_sections(doc: ParsedDocument) -> list[dict[str, Any]]:
    sections: list[dict[str, Any]] = []
    idx = 0
    for block in doc.blocks:
        if idx >= MAX_SECTIONS_PER_SOURCE:
            doc.warnings.append("Maximum section count reached; remaining blocks truncated.")
            break
        stype = str(block.get("section_type") or "paragraph-group")
        if stype not in SECTION_TYPES:
            stype = "paragraph-group"
        heading = str(block.get("heading") or "").strip()[:240]
        raw_text = normalize_text(str(block.get("text") or ""))
        if not raw_text:
            continue
        locator = block.get("locator") if isinstance(block.get("locator"), dict) else {}

        # Split deterministically if UTF-8 size exceeds 64 KiB
        encoded = raw_text.encode("utf-8")
        if len(encoded) <= MAX_SECTION_BYTES:
            chunks = [raw_text]
        else:
            chunks = []
            step = MAX_SECTION_BYTES // 2  # safe char bound
            for start in range(0, len(raw_text), step):
                part = raw_text[start : start + step]
                while len(part.encode("utf-8")) > MAX_SECTION_BYTES and len(part) > 1:
                    part = part[: len(part) // 2]
                if part:
                    chunks.append(part)

        for chunk_idx, chunk in enumerate(chunks):
            if idx >= MAX_SECTIONS_PER_SOURCE:
                break
            loc = dict(locator)
            if len(chunks) > 1:
                loc["part"] = chunk_idx + 1
            sections.append({
                "section_index": idx,
                "section_type": stype,
                "heading": heading,
                "normalized_text": chunk,
                "source_locator": loc,
                "character_count": len(chunk),
                "content_digest": compute_normalized_text_digest(chunk),
            })
            idx += 1
    return sections
