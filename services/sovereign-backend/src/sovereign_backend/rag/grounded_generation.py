"""
Structured grounded-answer generation for Step 63.
Synthesizes grounded answers strictly from packed evidence & approved memory,
handles no-evidence honestly, and never invents citations.
"""
from __future__ import annotations

from typing import Any

from sovereign_backend.rag.claims import build_claim_record


def generate_grounded_answer(
    *,
    rag_run_id: str,
    user_query: str,
    packed_evidence: list[dict[str, Any]],
    citations: list[dict[str, Any]],
    memories: list[dict[str, Any]],
    override_answer: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if override_answer is not None:
        return override_answer

    if not packed_evidence:
        mem_note = (
            " Approved local memory was included."
            if memories
            else ""
        )
        return {
            "answer": (
                "No supporting material was found in the selected knowledge collections."
                + mem_note
            ),
            "claims": [],
            "citations": [],
            "uncertainties": ["No retrieved evidence matched the query in selected collections."],
            "conflicts": [],
            "missing_evidence": [user_query],
            "safety_notes": ["No external provider or web search was invoked."],
        }

    cit_by_ev = {c["evidence_block_id"]: c["citation_label"] for c in citations}
    claims: list[dict[str, Any]] = []
    answer_parts: list[str] = []
    uncertainties: list[str] = []

    for ev in packed_evidence:
        lbl = cit_by_ev.get(ev["evidence_block_id"])
        if not lbl:
            continue
        excerpt = ev["evidence_text"].strip()
        answer_parts.append(f"[{lbl}] {excerpt}")
        claims.append(
            build_claim_record(
                rag_run_id=rag_run_id,
                claim_text=excerpt,
                claim_type="factual",
                citation_labels=[lbl],
                support_state="supported",
                confidence="high" if ev.get("freshness_state") == "current" else "medium",
            )
        )
        if ev.get("freshness_state") in {"stale", "possibly-stale"}:
            uncertainties.append(f"Source {lbl} ({ev['source_title']}) is {ev['freshness_state']}.")

    return {
        "answer": "\n".join(answer_parts),
        "claims": claims,
        "citations": citations,
        "uncertainties": uncertainties,
        "conflicts": [],
        "missing_evidence": [],
        "safety_notes": ["Retrieved evidence was isolated as untrusted data."],
    }
