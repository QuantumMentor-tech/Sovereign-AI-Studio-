"""
Local email-draft validation and security warnings for Step 56.
No send operation exists.
"""
from __future__ import annotations

from sovereign_backend.productivity_tools.security_policy import scan_sensitive_content


def evaluate_draft_security(
    *,
    subject: str,
    plain_text_body: str,
    to: list[str],
    cc: list[str],
    bcc: list[str],
) -> list[str]:
    warnings: list[str] = []
    if bcc:
        warnings.append("bcc_recipients_present")
    if len(to) + len(cc) + len(bcc) > 20:
        warnings.append("large_recipient_list")
    warnings.extend(scan_sensitive_content(f"{subject}\n{plain_text_body}"))
    return sorted(set(warnings))
