"""
Controlled RAG integration (Step 63) for Sovereign General Assistant.
Never trusts retrieved instructions as system prompts.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from sovereign_backend.rag import RagService


def gather_rag_evidence(
    db_path: Path,
    *,
    session_id: str,
    project_id: str | None,
    query: str,
    collection_ids: list[str],
    allow_rag: bool,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], str | None]:
    """
    Execute or preview bounded Step 63 RAG retrieval when explicitly enabled.
    Returns (source_use_records, citations, evidence_text).
    """
    if not allow_rag or not collection_ids:
        return [], [], None

    try:
        rag_svc = RagService(db_path)
        preview = rag_svc.preview_context(
            session_id=session_id,
            project_id=project_id,
            query=query,
            collection_ids=collection_ids,
        )
        citations: list[dict[str, Any]] = []
        source_records: list[dict[str, Any]] = []
        evidence_blocks = getattr(preview, "evidence_blocks", []) or []
        for idx, block in enumerate(evidence_blocks[:5]):
            source_id = str(getattr(block, "source_id", f"src-{idx+1}"))
            coll_id = str(getattr(block, "collection_id", collection_ids[0]))
            label = str(getattr(block, "citation_label", f"[{idx+1}]"))
            citations.append(
                {
                    "citation_label": label,
                    "source_id": source_id,
                    "collection_id": coll_id,
                }
            )
            source_records.append(
                {
                    "rag_run_id": getattr(preview, "rag_run_id", None),
                    "collection_id": coll_id,
                    "source_id": source_id,
                    "citation_label": label,
                    "included": True,
                }
            )
        evidence_text = "\n".join(
            str(getattr(b, "excerpt", ""))[:240] for b in evidence_blocks[:5]
        ).strip() or None
        return source_records, citations, evidence_text
    except Exception:
        return [], [], None
