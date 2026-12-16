"""
Terminology consistency detector for Step 66: Sovereign Writing and Publishing Agent.
Detects prohibited forms without silent semantic replacement.
"""
from __future__ import annotations


def check_terminology(
    content: str,
    rules: list[dict[str, object]],
) -> list[dict[str, object]]:
    issues: list[dict[str, object]] = []
    lower = content.lower()
    for rule in rules:
        preferred = str(rule.get("preferred_form", ""))
        for bad in rule.get("prohibited_forms", []) or []:  # type: ignore[union-attr]
            bad_s = str(bad)
            if bad_s and bad_s.lower() in lower:
                issues.append(
                    {
                        "category": "terminology",
                        "severity": "medium",
                        "location": "body",
                        "description": f"Prohibited term '{bad_s}' used instead of '{preferred}'.",
                        "suggested_change": f"Consider replacing '{bad_s}' with '{preferred}'.",
                        "requires_source": False,
                    }
                )
    return issues
