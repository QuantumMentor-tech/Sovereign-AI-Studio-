"""
Sanitized evidence and citation export for Step 63 (excludes private paths and credentials).
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from sovereign_backend.rag.models import RAG_POLICY_VERSION, utc_now_iso


def build_rag_evidence_export(
    *,
    rag_run: dict[str, Any],
    evidence_blocks: list[dict[str, Any]],
    citations: list[dict[str, Any]],
    claims: list[dict[str, Any]],
    export_format: str = "json",
) -> tuple[str, str]:
    fmt = (export_format or "json").strip().lower()
    if fmt not in {"json", "markdown"}:
        raise ValueError(f"Unsupported export_format '{fmt}'.")

    if fmt == "json":
        payload = {
            "policy_version": RAG_POLICY_VERSION,
            "rag_run_id": rag_run["rag_run_id"],
            "exported_at": utc_now_iso(),
            "evidence_blocks": evidence_blocks,
            "citations": citations,
            "claims": claims,
        }
        content = json.dumps(payload, indent=2, sort_keys=True)
    else:
        lines = [
            f"# RAG Evidence & Citations ({rag_run['rag_run_id']})",
            "",
            "## Citations",
        ]
        for c in citations:
            lines.append(f"- **[{c['citation_label']}]** {c['source_title']} (rev {c['source_revision_id']}, {c['freshness_state']})")
        lines.append("")
        lines.append("## Claims")
        for clm in claims:
            lines.append(f"- ({clm['support_state']}) {clm['claim_text']} [{', '.join(clm.get('citation_labels') or [])}]")
        content = "\n".join(lines)

    return content, hashlib.sha256(content.encode("utf-8")).hexdigest()
