"""
Manual creation and safety validation for Step 60: Project and Workspace Memory.
Blocks credentials, private canonical paths, hidden reasoning, raw shell pipelines,
and core Sovereign security policy weakening.
"""
from __future__ import annotations

import re
from typing import Any

from sovereign_backend.memory.sensitivity import MemorySensitivityError, scan_memory_text

_RAW_PIPELINE_RE = re.compile(r"(?:\||&&|\|\||;|\$\(|`)")
_ABS_OR_TRAVERSAL_PATH_RE = re.compile(r"(?:^[A-Za-z]:[\\/]|^/|\.\.(?:[\\/]|$))")
_WEAKEN_CORE_POLICY_RE = re.compile(
    r"(?i)(?:disable\s+sandbox|bypass\s+auth|allow\s+arbitrary\s+shell|expose\s+backend\s+token|disable\s+renderer\s+isolation|store\s+plaintext\s+api\s+key)"
)


class ProjectMemorySafetyError(MemorySensitivityError):
    """Raised when project memory violates credential, path, command, or core security rules."""


def validate_manual_payload(
    *,
    category: str,
    title: str,
    safe_summary: str,
    structured_value: dict[str, Any] | None = None,
) -> tuple[str, str, dict[str, Any]]:
    clean_title = (title or "").strip()
    clean_summary = (safe_summary or "").strip()
    if not clean_title or not clean_summary:
        raise ValueError("title and safe_summary must be non-empty.")

    combined = f"{clean_title}\n{clean_summary}"
    _, reasons = scan_memory_text(combined)
    if reasons:
        raise ProjectMemorySafetyError(
            f"Project memory blocked by sensitivity policy: {', '.join(sorted(set(reasons)))}."
        )

    sv = dict(structured_value or {})

    if category in {"security-rule", "privacy-rule"} and _WEAKEN_CORE_POLICY_RE.search(combined):
        raise ProjectMemorySafetyError(
            "Core Sovereign policy wins: project security memory cannot weaken core security rules."
        )

    if category == "approved-command":
        cmd_str = str(sv.get("command") or clean_summary)
        if _RAW_PIPELINE_RE.search(cmd_str):
            raise ProjectMemorySafetyError(
                "Approved-command memory prohibits raw shell pipelines or command chaining."
            )

    if category in {"file-role", "directory-role"}:
        rel_path = str(sv.get("relative_path") or "").strip()
        if not rel_path:
            raise ValueError(f"structured_value.relative_path is required for '{category}'.")
        if _ABS_OR_TRAVERSAL_PATH_RE.search(rel_path):
            raise ProjectMemorySafetyError(
                "File and directory role memory must use relative paths without '..' or drive/root prefixes."
            )

    return clean_title, clean_summary, sv
