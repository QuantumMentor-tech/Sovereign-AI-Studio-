"""
Typed context block builders with explicit trust levels for Step 63.
"""
from __future__ import annotations

import hashlib
import uuid
from typing import Any

from sovereign_backend.rag.models import estimate_tokens


def make_context_block(
    *,
    rag_run_id: str,
    block_type: str,
    source_reference: str,
    trust_level: str,
    text: str,
    priority: int,
    inclusion_reason: str,
    position: int,
) -> dict[str, Any]:
    return {
        "context_block_id": f"cblk_{uuid.uuid4().hex[:14]}",
        "rag_run_id": rag_run_id,
        "block_type": block_type,
        "source_reference": source_reference,
        "trust_level": trust_level,
        "text": text,
        "token_estimate": estimate_tokens(text),
        "priority": priority,
        "inclusion_reason": inclusion_reason,
        "content_digest": hashlib.sha256((text or "").encode("utf-8")).hexdigest(),
        "position": position,
    }
