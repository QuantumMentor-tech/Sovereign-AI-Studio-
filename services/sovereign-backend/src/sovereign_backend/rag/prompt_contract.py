"""
Structured model prompt contract separating Trusted Instructions, Untrusted Evidence,
User Request, and Output Contract for Step 63.
"""
from __future__ import annotations

from typing import Any


def build_isolated_rag_prompt(context_blocks: list[dict[str, Any]]) -> dict[str, Any]:
    trusted_instructions = [b.get("text", b["source_reference"]) for b in context_blocks if b["block_type"] in {"system-policy", "task-constraint"}]
    memories = [b.get("text", b["source_reference"]) for b in context_blocks if b["block_type"] in {"session-memory", "long-term-memory", "project-memory"}]
    evidence = [b.get("text", b["source_reference"]) for b in context_blocks if b["block_type"] == "retrieved-evidence"]
    user_req = next((b.get("text", b["source_reference"]) for b in context_blocks if b["block_type"] == "current-user-request"), "")
    return {
        "trusted_instructions": trusted_instructions,
        "approved_memories": memories,
        "untrusted_retrieved_evidence": evidence,
        "user_request": user_req,
        "output_contract": {
            "required_fields": ["answer", "claims", "citations", "uncertainties", "conflicts", "missing_evidence", "safety_notes"]
        },
    }
