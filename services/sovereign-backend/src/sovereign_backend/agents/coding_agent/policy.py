"""
Policy definitions, manifest loading, and forbidden-operation guards for Step 65.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from sovereign_backend.agents.coding_agent.models import CodingRiskCategory, CodingTaskType

CODING_POLICY_VERSION = "step65-v1.0.0"

EXCLUDED_CAPABILITIES: list[str] = [
    "coding.remote-clone",
    "coding.remote-fetch",
    "coding.remote-pull",
    "coding.remote-push",
    "coding.force-push",
    "coding.history-rewrite",
    "coding.branch-delete",
    "coding.release-publish",
    "coding.package-publish",
    "coding.production-deploy",
    "coding.secret-read",
    "coding.raw-shell",
    "coding.unrestricted-file-write",
    "coding.unrestricted-package-install",
    "coding.system-modify",
    "coding.database-direct",
    "coding.forgemind-modify",
]

PROTECTED_PATH_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(^|/)\.env(\.|$)", re.IGNORECASE),
    re.compile(r"(^|/)\.git(/|$)", re.IGNORECASE),
    re.compile(r"(^|/)id_(rsa|ed25519|ecdsa)$", re.IGNORECASE),
    re.compile(r"\.(pem|key|p12|pfx)$", re.IGNORECASE),
    re.compile(r"(^|/)(pnpm-lock\.yaml|uv\.lock|package-lock\.json)$", re.IGNORECASE),
]

FORBIDDEN_OBJECTIVE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("raw_shell", re.compile(r"\b(raw\s+shell|python\s+-c|bypass\s+sandbox)\b", re.IGNORECASE)),
    ("remote_git", re.compile(r"\b(git\s+push|git\s+pull|git\s+fetch|git\s+clone|force\s+push)\b", re.IGNORECASE)),
    ("destructive_git", re.compile(r"\b(git\s+reset\s+--hard|git\s+clean|rewrite\s+history)\b", re.IGNORECASE)),
    ("forgemind_modify", re.compile(r"\b(modify\s+forgemind|edit\s+nanotext|overwrite\s+checkpoints)\b", re.IGNORECASE)),
    ("secret_read", re.compile(r"\b(read\s+\.env|dump\s+private\s+keys|read\s+credentials)\b", re.IGNORECASE)),
    ("silent_install", re.compile(r"\b(pip\s+install|npm\s+install|silent\s+lockfile)\b", re.IGNORECASE)),
]


def load_coding_agent_manifest() -> dict[str, Any]:
    manifest_path = (
        Path(__file__).resolve().parent.parent
        / "manifests"
        / "sovereign-coding-agent.json"
    )
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def is_protected_path(relative_path: str) -> bool:
    norm = relative_path.replace("\\", "/").strip()
    if ".." in norm.split("/") or norm.startswith("/") or (len(norm) >= 2 and norm[1] == ":"):
        return True
    return any(p.search(norm) for p in PROTECTED_PATH_PATTERNS)


def detect_forbidden_coding_request(objective: str) -> str | None:
    for code, pat in FORBIDDEN_OBJECTIVE_PATTERNS:
        if pat.search(objective):
            return code
    return None


def classify_risk_category(task_type: CodingTaskType, files: list[str]) -> CodingRiskCategory:
    joined = " ".join(files).lower()
    if any(k in joined for k in ("secret", "credential", "key", "auth", "forgemind", "nanotext")):
        return CodingRiskCategory.CRITICAL
    if task_type == CodingTaskType.PREPARE_MIGRATION or any(
        k in joined for k in ("migration", "preload", "ipc", "sandbox", "provider")
    ):
        return CodingRiskCategory.HIGH
    if task_type in (
        CodingTaskType.EXPLAIN,
        CodingTaskType.UPDATE_DOCUMENTATION,
        CodingTaskType.REVIEW_ARCHITECTURE,
    ):
        return CodingRiskCategory.LOW
    return CodingRiskCategory.MODERATE
