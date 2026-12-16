"""
Recipient review for Step 67: detects reply-all, BCC, duplicates, external domains,
and confidentiality conflicts. Never hides BCC.
"""
from __future__ import annotations

from sovereign_backend.agents.business_agent.confidentiality import (
    check_confidentiality_conflicts,
)
from sovereign_backend.agents.business_agent.models import (
    BusinessEmailDraftRecord,
    EmailDraftType,
)


def review_recipients(draft: BusinessEmailDraftRecord) -> list[str]:
    warnings: list[str] = []
    all_recips = draft.to + draft.cc + draft.bcc

    if draft.draft_type == EmailDraftType.REPLY_ALL:
        warnings.append("Reply-all draft: verify every recipient before exporting.")

    if draft.bcc:
        warnings.append(
            f"BCC recipients present ({len(draft.bcc)}): all BCC addresses remain visible for review."
        )

    seen: set[str] = set()
    for r in all_recips:
        addr = r.email_address.lower()
        if addr in seen:
            warnings.append(f"Duplicate recipient detected: {r.email_address}")
        seen.add(addr)

    warnings.extend(
        check_confidentiality_conflicts(
            confidentiality=draft.confidentiality,
            recipients=all_recips,
        )
    )
    return warnings
