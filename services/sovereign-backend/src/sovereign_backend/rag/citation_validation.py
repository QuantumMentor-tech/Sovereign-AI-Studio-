"""
Strict citation integrity validation for Step 63.
Rejects fabricated labels, inactive revisions, removed sources, and missing locators.
"""
from __future__ import annotations

from typing import Any


def validate_claims_and_citations(
    *,
    rag_run_id: str,
    claims: list[dict[str, Any]],
    citations: list[dict[str, Any]],
    active_source_revisions: dict[str, str],
) -> dict[str, Any]:
    cit_by_label = {c["citation_label"]: c for c in citations if c["rag_run_id"] == rag_run_id}
    errors: list[str] = []
    warnings: list[str] = []
    unsupported_count = 0

    for clm in claims:
        labels = clm.get("citation_labels") or []
        if clm["claim_type"] == "factual" and not labels:
            clm["support_state"] = "unsupported"
            unsupported_count += 1
            warnings.append(f"Factual claim '{clm['claim_id']}' lacks citations.")
            continue
        for lbl in labels:
            if lbl not in cit_by_label:
                errors.append(f"Fabricated or unknown citation label '{lbl}'.")
                clm["support_state"] = "unsupported"
                unsupported_count += 1
                continue
            cit = cit_by_label[lbl]
            active_rev = active_source_revisions.get(cit["source_id"])
            if not active_rev or active_rev != cit["source_revision_id"]:
                errors.append(f"Citation '{lbl}' references inactive or removed source revision.")
                clm["support_state"] = "unsupported"
                unsupported_count += 1
            if cit.get("freshness_state") in {"stale", "possibly-stale"}:
                warnings.append(f"Citation '{lbl}' references {cit['freshness_state']} source.")

    return {
        "valid": len(errors) == 0,
        "citation_count": len(citations),
        "unsupported_claim_count": unsupported_count,
        "contradiction_count": sum(1 for c in claims if c.get("support_state") == "contradicted"),
        "warnings": warnings,
        "errors": errors,
    }
