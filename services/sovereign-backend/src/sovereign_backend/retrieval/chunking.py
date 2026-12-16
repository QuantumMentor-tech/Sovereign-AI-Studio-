"""
Deterministic format-aware retrieval chunking for Step 62.
"""
from __future__ import annotations

import hashlib
import uuid
from typing import Any

from sovereign_backend.retrieval.token_estimation import estimate_chunk_tokens

_SECTION_TO_CHUNK_TYPE = {
    "title": "narrative",
    "heading": "narrative",
    "paragraph-group": "narrative",
    "list": "list",
    "code-block": "code",
    "table-summary": "table",
    "spreadsheet-range": "spreadsheet-range",
    "json-record-group": "structured-record",
    "xml-element-group": "structured-record",
    "email-header": "email-header",
    "email-body": "email-body",
    "manual": "narrative",
}


def _digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def build_chunks_for_revision(
    *,
    collection_id: str,
    project_id: str | None,
    workspace_id: str | None,
    source_id: str,
    source_revision_id: str,
    normalized_document_id: str,
    sections: list[dict[str, Any]],
    tables: list[dict[str, Any]],
    profile: dict[str, Any],
    generation_id: str,
    created_at: str,
) -> list[dict[str, Any]]:
    max_chars = int(profile["maximum_tokens"]) * 4
    target_chars = int(profile["target_tokens"]) * 4
    overlap_chars = int(profile["overlap_tokens"]) * 4
    chunks: list[dict[str, Any]] = []
    chunk_idx = 0

    for sec in sections:
        stype = _SECTION_TO_CHUNK_TYPE.get(sec.get("section_type", "paragraph-group"), "narrative")
        text = (sec.get("normalized_text") or "").strip()
        if not text:
            continue
        heading = sec.get("heading") or ""
        locator = sec.get("source_locator") or {}

        if len(text) <= max_chars or stype in {"table", "structured-record", "email-header"}:
            parts = [text]
        else:
            parts = []
            step = max(100, target_chars - (overlap_chars if stype == "narrative" else 0))
            pos = 0
            while pos < len(text):
                part = text[pos : pos + target_chars].strip()
                if part:
                    parts.append(part)
                if pos + target_chars >= len(text):
                    break
                pos += step

        for p_idx, part in enumerate(parts):
            tok_est, tok_conf = estimate_chunk_tokens(part)
            loc = dict(locator)
            if len(parts) > 1:
                loc["chunk_part"] = p_idx + 1
            chunks.append({
                "retrieval_chunk_id": str(uuid.uuid4()),
                "knowledge_collection_id": collection_id,
                "project_id": project_id,
                "workspace_id": workspace_id,
                "source_id": source_id,
                "source_revision_id": source_revision_id,
                "normalized_document_id": normalized_document_id,
                "section_id": sec["knowledge_section_id"],
                "table_id": None,
                "chunk_index": chunk_idx,
                "chunk_type": stype,
                "normalized_text": part,
                "token_estimate": tok_est,
                "token_confidence": tok_conf,
                "character_count": len(part),
                "source_locator": loc,
                "heading_path": heading,
                "metadata": {"section_type": sec.get("section_type", "")},
                "content_digest": _digest(f"{source_revision_id}:{chunk_idx}:{part}"),
                "chunking_profile_id": profile["chunking_profile_id"],
                "chunking_profile_version": profile["profile_version"],
                "generation_id": generation_id,
                "created_at": created_at,
            })
            chunk_idx += 1

    # Table chunks preserve headers in every chunk
    for tbl in tables:
        headers = tbl.get("column_headers") or []
        rows = tbl.get("preview_rows") or []
        header_line = " | ".join(str(h) for h in headers)
        rows_per_chunk = 10
        row_groups = [rows[i : i + rows_per_chunk] for i in range(0, max(1, len(rows)), rows_per_chunk)]
        for g_idx, grp in enumerate(row_groups):
            lines = [f"Table: {tbl.get('title', '')}"]
            if header_line:
                lines.append(header_line)
            for r in grp:
                lines.append(" | ".join(str(c) for c in r))
            txt = "\n".join(lines).strip()
            tok_est, tok_conf = estimate_chunk_tokens(txt)
            loc = dict(tbl.get("source_locator") or {})
            loc["table_chunk"] = g_idx + 1
            chunks.append({
                "retrieval_chunk_id": str(uuid.uuid4()),
                "knowledge_collection_id": collection_id,
                "project_id": project_id,
                "workspace_id": workspace_id,
                "source_id": source_id,
                "source_revision_id": source_revision_id,
                "normalized_document_id": normalized_document_id,
                "section_id": tbl.get("section_id"),
                "table_id": tbl["knowledge_table_id"],
                "chunk_index": chunk_idx,
                "chunk_type": "table",
                "normalized_text": txt,
                "token_estimate": tok_est,
                "token_confidence": tok_conf,
                "character_count": len(txt),
                "source_locator": loc,
                "heading_path": tbl.get("title", ""),
                "metadata": {"row_count": tbl.get("row_count", 0)},
                "content_digest": _digest(f"{source_revision_id}:{chunk_idx}:{txt}"),
                "chunking_profile_id": profile["chunking_profile_id"],
                "chunking_profile_version": profile["profile_version"],
                "generation_id": generation_id,
                "created_at": created_at,
            })
            chunk_idx += 1

    return chunks
