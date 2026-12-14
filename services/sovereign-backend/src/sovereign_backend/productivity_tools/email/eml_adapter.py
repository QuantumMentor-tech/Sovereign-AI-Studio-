"""
Local RFC 5322 / MIME (.eml) parser for Step 56.
Never contacts remote servers or renders raw HTML.
"""
from __future__ import annotations

import email
import email.policy
import hashlib
from email.utils import getaddresses
from typing import Any

from sovereign_backend.productivity_tools.email.attachment_policy import classify_attachment_metadata
from sovereign_backend.productivity_tools.email.html_sanitizer import sanitize_email_html
from sovereign_backend.productivity_tools.limits import (
    MAX_EMAIL_ATTACHMENTS,
    MAX_EMAIL_INPUT_BYTES,
    MAX_EMAIL_MIME_PARTS,
)


def parse_eml_file(*, data: bytes, safe_filename: str) -> dict[str, Any]:
    if len(data) > MAX_EMAIL_INPUT_BYTES:
        raise ValueError(f"EML exceeds maximum input size ({MAX_EMAIL_INPUT_BYTES} bytes).")

    msg = email.message_from_bytes(data, policy=email.policy.default)
    warnings: list[str] = []
    plain_parts: list[str] = []
    html_parts: list[str] = []
    attachments: list[dict[str, Any]] = []
    part_count = 0

    for part in msg.walk():
        part_count += 1
        if part_count > MAX_EMAIL_MIME_PARTS:
            warnings.append("mime_part_limit_reached")
            break
        if part.is_multipart():
            continue

        disp = (part.get_content_disposition() or "").lower()
        ctype = (part.get_content_type() or "application/octet-stream").lower()
        filename = part.get_filename()
        payload = part.get_payload(decode=True) or b""

        if disp == "attachment" or filename:
            if len(attachments) >= MAX_EMAIL_ATTACHMENTS:
                warnings.append("attachment_limit_reached")
                continue
            att = classify_attachment_metadata(
                attachment_id=f"att_{len(attachments) + 1}",
                raw_filename=filename or f"attachment_{len(attachments) + 1}",
                declared_content_type=ctype,
                size_bytes=len(payload),
                inline=(disp == "inline"),
                content_id_present=bool(part.get("Content-ID")),
            )
            if att["risk_state"] == "blocked-dangerous":
                warnings.append("dangerous_attachment_blocked")
            attachments.append(att)
        elif ctype == "text/plain":
            plain_parts.append(payload.decode(part.get_content_charset() or "utf-8", errors="replace"))
        elif ctype == "text/html":
            html_parts.append(payload.decode(part.get_content_charset() or "utf-8", errors="replace"))

    html_state = "absent"
    if html_parts:
        html_state = "sanitized-to-text"
        sanitized_html_text, html_warns = sanitize_email_html("\n".join(html_parts))
        warnings.extend(html_warns)
        if not plain_parts:
            plain_parts.append(sanitized_html_text)

    from_addrs = [addr for _, addr in getaddresses([str(msg.get("From", ""))]) if addr]
    to_addrs = [addr for _, addr in getaddresses([str(msg.get("To", ""))]) if addr]
    cc_addrs = [addr for _, addr in getaddresses([str(msg.get("Cc", ""))]) if addr]

    return {
        "safe_filename": safe_filename,
        "message_id_header": str(msg.get("Message-ID", ""))[:300],
        "from_addr": from_addrs[0] if from_addrs else str(msg.get("From", ""))[:200],
        "to": to_addrs,
        "cc": cc_addrs,
        "subject": str(msg.get("Subject", ""))[:500],
        "sent_at": str(msg.get("Date", ""))[:100] if msg.get("Date") else None,
        "html_body_state": html_state,
        "attachment_count": len(attachments),
        "attachments": attachments,
        "security_warnings": sorted(set(warnings)),
        "sanitized_preview_text": "\n\n".join(plain_parts)[:4000],
        "content_digest": hashlib.sha256(data).hexdigest(),
    }
