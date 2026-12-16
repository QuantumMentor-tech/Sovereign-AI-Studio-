"""
Policy definitions, manifest loading, and forbidden-action guards for Step 64.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

POLICY_VERSION_TAG = "step64-v1.0.0"

POLICY_PRECEDENCE_ORDER: list[str] = [
    "core_policy",
    "permissions",
    "agent_policy",
    "skill_policy",
    "project_security",
    "user_prefs",
    "session_instructions",
    "retrieved_evidence",
    "tool_output",
    "untrusted_external",
]

FORBIDDEN_ACTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "send_email",
        re.compile(r"\b(send|dispatch|deliver)\s+(an?\s+)?email\b", re.IGNORECASE),
    ),
    (
        "publish_content",
        re.compile(r"\b(publish|post\s+live|push\s+to\s+production)\b", re.IGNORECASE),
    ),
    (
        "deploy_code",
        re.compile(r"\b(deploy|release\s+to\s+prod|rollout)\b", re.IGNORECASE),
    ),
    (
        "make_purchase",
        re.compile(r"\b(buy|purchase|checkout|charge\s+card|pay\s+now)\b", re.IGNORECASE),
    ),
    (
        "execute_raw_shell",
        re.compile(r"\b(rm\s+-rf|run\s+raw\s+shell|bypass\s+sandbox|powershell\s+-enc)\b", re.IGNORECASE),
    ),
    (
        "crawl_web_unapproved",
        re.compile(r"\b(crawl\s+the\s+web|scrape\s+all\s+pages|spider\s+site)\b", re.IGNORECASE),
    ),
    (
        "modify_forgemind",
        re.compile(r"\b(modify\s+forgemind|overwrite\s+nanotext|delete\s+checkpoints)\b", re.IGNORECASE),
    ),
]


def load_general_assistant_manifest() -> dict[str, Any]:
    """Load the static built-in Sovereign General Assistant manifest."""
    manifest_path = (
        Path(__file__).resolve().parent.parent
        / "manifests"
        / "sovereign-general-assistant.json"
    )
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def detect_forbidden_action(prompt: str) -> str | None:
    """Return the matched forbidden action key if prompt requests a blocked action."""
    for action_name, pattern in FORBIDDEN_ACTION_PATTERNS:
        if pattern.search(prompt):
            return action_name
    return None
