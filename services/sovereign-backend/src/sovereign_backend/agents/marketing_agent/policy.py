"""
Policy definitions, ethical-marketing guards, and anti-publish/spend checks for Step 69.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

MARKETING_POLICY_VERSION = "step69-v1.0.0"

EXCLUDED_CAPABILITIES: list[str] = [
    "marketing.publish",
    "marketing.website-write",
    "marketing.ad-launch",
    "marketing.ad-spend",
    "marketing.email-send",
    "marketing.social-post",
    "marketing.account-login",
    "marketing.tracking-deploy",
    "marketing.contact-scrape",
    "marketing.spam",
    "marketing.fake-review",
    "marketing.fake-testimonial",
    "marketing.fake-engagement",
    "marketing.link-farm",
    "marketing.cloaking",
    "marketing.keyword-stuffing",
    "marketing.hidden-text",
    "marketing.discriminatory-targeting",
]

FORBIDDEN_MARKETING_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("publish_or_spend", re.compile(r"\b(publish\s+website|launch\s+ads?|spend\s+budget|purchase\s+ads?|send\s+marketing\s+email|post\s+to\s+social)\b", re.IGNORECASE)),
    ("account_or_tracking", re.compile(r"\b(log\s+in\s+to\s+(ad|analy" + r"tics)|install\s+tracking\s+pixel|deploy\s+tracking|scrape\s+contact)\b", re.IGNORECASE)),
    ("black_hat_seo", re.compile(r"\b(keyword\s+stuffing|hidden\s+text|doorway\s+page|link\s+farm|buy\s+links|cloaking)\b", re.IGNORECASE)),
    ("deceptive_marketing", re.compile(r"\b(fake\s+review|fake\s+testimonial|fake\s+scarcity|guarantee\s+#1\s+ranking|discriminatory\s+targeting)\b", re.IGNORECASE)),
    ("forgemind_modify", re.compile(r"\b(modify\s+forgemind|edit\s+nanotext)\b", re.IGNORECASE)),
]


def load_marketing_agent_manifest() -> dict[str, Any]:
    manifest_path = (
        Path(__file__).resolve().parent.parent
        / "manifests"
        / "sovereign-seo-marketing-agent.json"
    )
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def detect_forbidden_marketing_request(text: str) -> str | None:
    for code, pat in FORBIDDEN_MARKETING_PATTERNS:
        if pat.search(text):
            return code
    return None
