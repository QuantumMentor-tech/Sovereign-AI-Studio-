"""
Claim validation helper for Step 69.
"""
from __future__ import annotations

import re

_GUARANTEE_RE = re.compile(r"\b(guaranteed\s+#?1|100%\s+guaranteed|proven\s+to\s+rank)\b", re.IGNORECASE)


def review_marketing_claims(text: str) -> list[str]:
    warnings: list[str] = []
    if _GUARANTEE_RE.search(text):
        warnings.append("Unsupported performance guarantee detected; remove or qualify with evidence.")
    return warnings
