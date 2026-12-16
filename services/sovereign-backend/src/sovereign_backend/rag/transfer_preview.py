"""
External-provider RAG transfer preview, secret/path scanning, and exact-evidence binding
for Step 63.
"""
from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from sovereign_backend.memory.sensitivity import scan_memory_text
from sovereign_backend.rag.models import utc_now_iso


def build_external_transfer_preview(
    *,
    rag_run_id: str,
    provider: str,
    model: str,
    packed_evidence: list[dict[str, Any]],
    memories: list[dict[str, Any]],
    total_tokens: int,
) -> dict[str, Any]:
    redactions: list[str] = []
    blocked: list[str] = []
    approx_chars = 0
    for ev in packed_evidence:
        txt = ev.get("evidence_text") or ""
        approx_chars += len(txt)
        _, reasons = scan_memory_text(txt)
        if reasons:
            blocked.append(f"{ev['source_id']}: {','.join(reasons)}")

    mem_cats = sorted({m["memory_source"] for m in memories})
    for m in memories:
        approx_chars += len(m.get("content") or "")
        if m.get("sensitivity") in {"confidential", "restricted"}:
            blocked.append(f"sensitive_memory:{m['memory_id']}")

    ev_digest = hashlib.sha256(
        json.dumps([e["evidence_block_id"] for e in packed_evidence], sort_keys=True).encode("utf-8")
    ).hexdigest()
    now = datetime.now(timezone.utc)
    expires = (now + timedelta(minutes=10)).isoformat()
    approx_cost = round((total_tokens / 1000.0) * 0.002, 6)

    return {
        "preview_id": f"rprev_{uuid.uuid4().hex[:14]}",
        "rag_run_id": rag_run_id,
        "provider": provider,
        "model": model,
        "source_count": len({e["source_id"] for e in packed_evidence}),
        "evidence_count": len(packed_evidence),
        "memory_categories": mem_cats,
        "sensitivity": "confidential" if blocked else "internal",
        "approx_chars": approx_chars,
        "approx_tokens": total_tokens,
        "estimated_cost_usd": approx_cost,
        "redaction_results": redactions,
        "blocked_content": blocked,
        "evidence_digest": ev_digest,
        "status": "pending",
        "expires_at": expires,
        "created_at": utc_now_iso(),
    }
