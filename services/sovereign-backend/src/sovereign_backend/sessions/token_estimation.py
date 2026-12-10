"""
Adapter-aware token estimation — Step 35.
Priority:
1. Verified local tokenizer capability from prepared runtime
2. Safe tokenizer metadata with an installed trusted tokenizer
3. Runtime adapter estimation method
4. Conservative UTF-8 heuristic: ceil(utf8_bytes / 3), confidence='inferred'

Never contacts remote tokenizer services.
"""
from __future__ import annotations
import math
from dataclasses import dataclass
from typing import Callable, Optional

from sovereign_backend.sessions.models import TokenEstimateConfidence

__all__ = [
    "TokenEstimate",
    "estimate_tokens_heuristic",
    "estimate_tokens",
    "combine_confidence",
]


@dataclass(frozen=True)
class TokenEstimate:
    token_count: int
    confidence: TokenEstimateConfidence


def estimate_tokens_heuristic(text: str) -> TokenEstimate:
    """Conservative UTF-8 byte-based heuristic: ceil(UTF-8 bytes / 3)."""
    if not text:
        return TokenEstimate(token_count=0, confidence="inferred")
    byte_len = len(text.encode("utf-8"))
    return TokenEstimate(token_count=math.ceil(byte_len / 3), confidence="inferred")


def estimate_tokens(
    text: str,
    *,
    runtime_tokenizer_fn: Optional[Callable[[str], int]] = None,
    trusted_metadata_tokenizer_fn: Optional[Callable[[str], int]] = None,
    adapter_estimate_fn: Optional[Callable[[str], int]] = None,
) -> TokenEstimate:
    """Estimate token count using strict local-only precedence."""
    if not text:
        if runtime_tokenizer_fn is not None:
            return TokenEstimate(token_count=0, confidence="verified")
        if trusted_metadata_tokenizer_fn is not None or adapter_estimate_fn is not None:
            return TokenEstimate(token_count=0, confidence="reported")
        return TokenEstimate(token_count=0, confidence="inferred")

    if runtime_tokenizer_fn is not None:
        try:
            count = int(runtime_tokenizer_fn(text))
            if count >= 0:
                return TokenEstimate(token_count=count, confidence="verified")
        except Exception:
            pass

    if trusted_metadata_tokenizer_fn is not None:
        try:
            count = int(trusted_metadata_tokenizer_fn(text))
            if count >= 0:
                return TokenEstimate(token_count=count, confidence="reported")
        except Exception:
            pass

    if adapter_estimate_fn is not None:
        try:
            count = int(adapter_estimate_fn(text))
            if count >= 0:
                return TokenEstimate(token_count=count, confidence="reported")
        except Exception:
            pass

    return estimate_tokens_heuristic(text)


_CONFIDENCE_RANK = {
    "unknown": 0,
    "inferred": 1,
    "reported": 2,
    "verified": 3,
}


def combine_confidence(confidences: list[TokenEstimateConfidence]) -> TokenEstimateConfidence:
    """Return the lowest confidence level among estimates."""
    if not confidences:
        return "inferred"
    lowest = min(confidences, key=lambda c: _CONFIDENCE_RANK.get(c, 0))
    return lowest
