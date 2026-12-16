"""
Retrieval orchestration connecting Step 62 search into Step 63 evidence candidates.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.rag.diversification import diversify_evidence_candidates
from sovereign_backend.rag.result_filtering import filter_retrieved_candidates
from sovereign_backend.retrieval.service import RetrievalService


def orchestrate_rag_retrieval(
    retrieval_svc: RetrievalService,
    *,
    query: str,
    collection_ids: list[str],
    retrieval_mode: str,
    project_id: str | None,
    workspace_id: str | None,
    selected_source_ids: list[str],
    blocked_source_ids: set[str],
    require_current_only: bool,
    top_k: int,
    maximum_sources: int,
    maximum_evidence_blocks: int,
) -> dict[str, Any]:
    if not collection_ids:
        return {"retrieval_mode": retrieval_mode, "selected": [], "excluded": [], "warnings": []}

    filters = {"source_id": selected_source_ids} if selected_source_ids else None
    search_res = retrieval_svc.search(
        query=query,
        collection_ids=collection_ids,
        retrieval_mode=retrieval_mode,
        project_id=project_id,
        workspace_id=workspace_id,
        metadata_filters=filters,
        top_k=top_k,
        include_snippets=True,
    )
    accepted, filtered_out = filter_retrieved_candidates(
        search_res["results"],
        blocked_source_ids=blocked_source_ids,
        require_current_only=require_current_only,
    )
    selected, overflow = diversify_evidence_candidates(
        accepted,
        maximum_evidence_blocks=maximum_evidence_blocks,
        maximum_sources=maximum_sources,
    )
    return {
        "retrieval_mode": search_res["retrieval_mode"],
        "selected": selected,
        "excluded": filtered_out + overflow,
        "warnings": search_res.get("warnings", []),
    }
