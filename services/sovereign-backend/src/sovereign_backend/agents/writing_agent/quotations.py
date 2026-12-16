"""
Quotation verification and copyright-length guard for Step 66.
Quotes must match bound source text and stay within max_quote_words.
"""
from __future__ import annotations

import re

from sovereign_backend.agents.writing_agent.models import SourceBindingInput

_QUOTE_RE = re.compile(r'"([^"]{10,})"')


def check_quotations(
    content: str,
    sources: list[SourceBindingInput],
    max_quote_words: int = 60,
) -> list[dict[str, object]]:
    issues: list[dict[str, object]] = []
    source_texts = [s.excerpt_text or "" for s in sources if s.active and s.excerpt_text]

    for match in _QUOTE_RE.finditer(content):
        quote = match.group(1).strip()
        words = quote.split()
        if len(words) > max_quote_words:
            issues.append(
                {
                    "category": "quotations",
                    "severity": "high",
                    "location": "body",
                    "description": f"Quotation exceeds {max_quote_words}-word copyright limit ({len(words)} words).",
                    "suggested_change": "Shorten excerpt or paraphrase with attribution.",
                    "requires_source": True,
                }
            )
        if not any(quote in st for st in source_texts):
            issues.append(
                {
                    "category": "quotations",
                    "severity": "high",
                    "location": "body",
                    "description": "Quoted text does not match any active bound source excerpt.",
                    "suggested_change": "Verify exact quote against source or remove quotation marks.",
                    "requires_source": True,
                }
            )
    return issues
