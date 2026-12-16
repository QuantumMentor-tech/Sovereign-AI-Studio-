"""
Previewed, sanitized, transactional import for Step 59: User Profile and Long-Term Memory.
"""
from __future__ import annotations

import hashlib
import json
from typing import Any

from sovereign_backend.memory.long_term.categories import (
    ProhibitedCategoryError,
    validate_category,
    validate_confidence,
    validate_context_eligibility,
    validate_priority,
    validate_scope,
)
from sovereign_backend.memory.long_term.models import DEFAULT_PRIORITY, compute_expires_at
from sovereign_backend.memory.long_term.sensitivity import (
    LongTermMemorySensitivityError,
    scan_long_term_memory_text,
)


def parse_import_payload(content: str, import_format: str = "json") -> list[dict[str, Any]]:
    fmt = (import_format or "json").strip().lower()
    if fmt != "json":
        raise ValueError(f"Unsupported import_format '{fmt}'. Only 'json' is supported.")
    data = json.loads(content)
    if isinstance(data, dict) and isinstance(data.get("items"), list):
        return [dict(x) for x in data["items"] if isinstance(x, dict)]
    if isinstance(data, list):
        return [dict(x) for x in data if isinstance(x, dict)]
    raise ValueError("Import payload must be a JSON object with an 'items' list or a JSON list.")


def evaluate_import_candidates(
    *,
    content: str,
    import_format: str,
    existing_items: list[dict[str, Any]],
) -> dict[str, Any]:
    candidates = parse_import_payload(content, import_format)
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    existing_keys = {
        (it["category"], it["title"].strip().lower(), it["statement"].strip().lower())
        for it in existing_items
        if it.get("status") != "deleted"
    }

    accepted: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []
    blocked: list[dict[str, Any]] = []

    for idx, raw in enumerate(candidates):
        title = str(raw.get("title") or "").strip()
        statement = str(raw.get("statement") or "").strip()
        category_raw = str(raw.get("category") or "")
        if not title or not statement:
            blocked.append({"index": idx, "title": title, "reason": "missing_title_or_statement"})
            continue
        try:
            cat = validate_category(category_raw)
            scope, scope_target = validate_scope(
                str(raw.get("scope") or "global"),
                raw.get("scope_target"),
            )
            conf = validate_confidence(str(raw.get("confidence") or "medium"))
            prio = validate_priority(int(raw.get("priority", DEFAULT_PRIORITY)))
            sens, elig = scan_long_term_memory_text(
                title,
                statement,
                requested_sensitivity=raw.get("sensitivity_category"),
                requested_eligibility=raw.get("context_eligibility"),
            )
            elig = validate_context_eligibility(elig)
            exp_policy = str(raw.get("expiration_policy") or "never")
            expires_at = compute_expires_at(exp_policy, raw.get("expires_at"))
        except (ProhibitedCategoryError, LongTermMemorySensitivityError, ValueError) as exc:
            blocked.append({"index": idx, "title": title, "reason": str(exc)})
            continue

        dedup_key = (cat, title.lower(), statement.lower())
        if dedup_key in existing_keys:
            skipped.append({"index": idx, "title": title, "reason": "duplicate_active_memory"})
            continue

        existing_keys.add(dedup_key)
        accepted.append({
            "category": cat,
            "scope": scope,
            "scope_target": scope_target,
            "title": title,
            "statement": statement,
            "structured_value": raw.get("structured_value") if isinstance(raw.get("structured_value"), dict) else {},
            "confidence": conf,
            "sensitivity_category": sens,
            "context_eligibility": elig,
            "priority": prio,
            "expiration_policy": exp_policy,
            "expires_at": expires_at,
        })

    return {
        "content_digest": digest,
        "total_candidates": len(candidates),
        "accepted": accepted,
        "skipped": skipped,
        "blocked": blocked,
    }
