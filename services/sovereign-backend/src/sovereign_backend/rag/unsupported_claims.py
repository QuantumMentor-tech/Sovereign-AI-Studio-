"""
Unsupported-claim and no-evidence handling helpers for Step 63.
"""
from __future__ import annotations

from typing import Any


def apply_unsupported_claim_policy(claims: list[dict[str, Any]]) -> list[dict[str, Any]]:
    for clm in claims:
        if clm.get("support_state") == "unsupported":
            clm["claim_text"] = f"[Unverified by selected sources] {clm['claim_text']}"
    return claims
