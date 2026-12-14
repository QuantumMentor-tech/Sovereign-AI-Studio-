"""
Hardened DOCX package inspector for Step 56.
Inspects ZIP relationships, blocks macros/OLE/external relationships, and extracts safe text.
"""
from __future__ import annotations

import hashlib
from typing import Any

from sovereign_backend.productivity_tools.limits import MAX_DOCUMENT_INPUT_BYTES
from sovereign_backend.productivity_tools.security_policy import (
    ActiveContentBlockedError,
    assert_safe_xml_bytes,
    assert_safe_zip_package,
)


def parse_docx_file(*, data: bytes, safe_filename: str) -> dict[str, Any]:
    if len(data) > MAX_DOCUMENT_INPUT_BYTES:
        raise ValueError(f"DOCX exceeds maximum input size ({MAX_DOCUMENT_INPUT_BYTES} bytes).")

    warnings: list[str] = []
    with assert_safe_zip_package(data) as zf:
        names = set(zf.namelist())
        if "word/document.xml" not in names:
            raise ValueError("Invalid DOCX package: missing word/document.xml.")

        # Check relationships for external templates, remote images, or hyperlinks
        for name in names:
            if name.endswith(".rels"):
                rels_root = assert_safe_xml_bytes(zf.read(name))
                for rel in rels_root:
                    if rel.attrib.get("TargetMode", "").lower() == "external":
                        rel_type = rel.attrib.get("Type", "").lower()
                        if "attachedtemplate" in rel_type or "oleobject" in rel_type:
                            raise ActiveContentBlockedError("External DOCX template or OLE relationship is prohibited.")
                        warnings.append("external_relationship_detected")

        doc_root = assert_safe_xml_bytes(zf.read("word/document.xml"))

    paragraphs: list[str] = []
    table_count = 0
    for elem in doc_root.iter():
        tag = elem.tag.split("}")[-1]
        if tag == "tbl":
            table_count += 1
        elif tag == "p":
            texts = [t.text for t in elem.iter() if t.tag.split("}")[-1] == "t" and t.text]
            joined = "".join(texts).strip()
            if joined:
                paragraphs.append(joined)

    return {
        "format": "docx",
        "title": safe_filename,
        "author": "unknown",
        "page_count": max(1, len(paragraphs) // 25),
        "section_count": 1,
        "paragraph_count": len(paragraphs),
        "table_count": table_count,
        "link_count": 0,
        "extraction_confidence": "high" if paragraphs else "low",
        "content_digest": hashlib.sha256(data).hexdigest(),
        "warnings": sorted(set(warnings)),
        "preview": {
            "headings": [],
            "paragraphs": paragraphs[:50],
            "text_excerpt": "\n\n".join(paragraphs[:20])[:4000],
        },
    }
