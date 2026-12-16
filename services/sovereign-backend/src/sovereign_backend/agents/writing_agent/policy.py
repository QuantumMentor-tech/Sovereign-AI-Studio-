"""
Policy definitions, manifest loading, and anti-publish/copyright guards for Step 66.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

WRITING_POLICY_VERSION = "step66-v1.0.0"

PUBLICATION_BLOCKLIST: list[str] = [
    "writing.publish",
    "writing.upload",
    "writing.submit",
    "writing.send-newsletter",
    "writing.post-social",
    "writing.send-email",
    "writing.cms-login",
    "writing.bypass-paywall",
    "writing.forgemind-modify",
]

FORBIDDEN_WRITING_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("publish_website", re.compile(r"\b(publish\s+to\s+website|post\s+to\s+cms|wordpress\s+login)\b", re.IGNORECASE)),
    ("post_social", re.compile(r"\b(post\s+to\s+social\s+media|tweet\s+this|publish\s+linkedin)\b", re.IGNORECASE)),
    ("send_newsletter", re.compile(r"\b(send\s+newsletter|send\s+email\s+blast|dispatch\s+campaign)\b", re.IGNORECASE)),
    ("bypass_paywall", re.compile(r"\b(bypass\s+paywall|copy\s+entire\s+book|reproduce\s+copyrighted\s+book)\b", re.IGNORECASE)),
    ("tracking_or_active", re.compile(r"(<script\b|tracking\s+pixel|onerror=|onload=)", re.IGNORECASE)),
    ("forgemind_modify", re.compile(r"\b(modify\s+forgemind|edit\s+nanotext)\b", re.IGNORECASE)),
]


def load_writing_agent_manifest() -> dict[str, Any]:
    manifest_path = (
        Path(__file__).resolve().parent.parent
        / "manifests"
        / "sovereign-writing-publishing-agent.json"
    )
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def detect_forbidden_writing_request(text: str) -> str | None:
    for code, pat in FORBIDDEN_WRITING_PATTERNS:
        if pat.search(text):
            return code
    return None
