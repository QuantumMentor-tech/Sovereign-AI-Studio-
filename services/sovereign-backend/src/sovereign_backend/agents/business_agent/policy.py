"""
Policy definitions, manifest loading, and anti-mailbox/send/restricted guards for Step 67.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

BUSINESS_POLICY_VERSION = "step67-v1.0.0"

EXCLUDED_CAPABILITIES: list[str] = [
    "email.send",
    "email.mailbox.read-live",
    "email.mailbox.write",
    "email.delete",
    "email.archive",
    "email.mark-read",
    "calendar.create",
    "calendar.update",
    "contacts.read",
    "contacts.write",
    "payment.execute",
    "invoice-authorize",
    "contract.sign",
    "legal.approve",
    "employment.decide",
    "financial.decide",
    "crm.write",
    "announcement.publish",
]

FORBIDDEN_BUSINESS_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("mailbox_or_send", re.compile(r"\b(connect\s+to\s+(gmail|outlook|imap|smtp|exchange)|send\s+email|read\s+live\s+inbox|delete\s+email)\b", re.IGNORECASE)),
    ("calendar_or_contacts", re.compile(r"\b(create\s+calendar\s+event|schedule\s+calendar|read\s+contacts|scrape\s+contact)\b", re.IGNORECASE)),
    ("restricted_execution", re.compile(r"\b(execute\s+payment|sign\s+contract|approve\s+legal\s+terms|hiring\s+decision|firing\s+decision|promise\s+refund)\b", re.IGNORECASE)),
    ("tracking_or_active", re.compile(r"(<script\b|tracking\s+pixel|onerror=|onload=)", re.IGNORECASE)),
    ("forgemind_modify", re.compile(r"\b(modify\s+forgemind|edit\s+nanotext)\b", re.IGNORECASE)),
]


def load_business_agent_manifest() -> dict[str, Any]:
    manifest_path = (
        Path(__file__).resolve().parent.parent
        / "manifests"
        / "sovereign-business-email-agent.json"
    )
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def detect_forbidden_business_request(text: str) -> str | None:
    for code, pat in FORBIDDEN_BUSINESS_PATTERNS:
        if pat.search(text):
            return code
    return None
