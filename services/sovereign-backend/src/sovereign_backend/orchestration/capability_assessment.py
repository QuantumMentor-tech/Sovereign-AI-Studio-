"""
Static capability assessment (Step 44).
"""
from __future__ import annotations

from sovereign_backend.orchestration.models import (
    ComplexityBand,
    IntentCategory,
    RequestedOutputKind,
    SensitivityCategory,
)


def assess_capabilities(
    *,
    primary_intent: IntentCategory,
    requested_output_kind: RequestedOutputKind,
    complexity_band: ComplexityBand,
    sensitivity_category: SensitivityCategory,
    request_text: str,
) -> list[str]:
    caps: list[str] = ["natural-language-generation"]
    lower = request_text.lower()

    if requested_output_kind == "structured-data":
        caps.append("structured-output")

    if primary_intent == "coding" or requested_output_kind == "code":
        caps.extend(["code-generation", "code-analysis"])

    if primary_intent == "research" or "web search" in lower or "latest news" in lower or "browse the web" in lower:
        caps.append("web-research")

    if len(request_text) > 6000 or complexity_band in ("complex", "multi-stage"):
        caps.append("long-context")

    if primary_intent == "model-development":
        caps.append("model-registry-read")
    if primary_intent == "dataset-work":
        caps.append("dataset-registry-read")
    if primary_intent in ("planning", "project-management"):
        caps.append("project-read")

    if sensitivity_category in ("credential-like", "regulated-or-high-risk", "confidential"):
        caps.append("sensitive-data-review")
        caps.append("user-confirmation")

    if "run shell" in lower or "execute command" in lower or "autonomous agent" in lower:
        caps.append("future-tool-use")
        caps.append("future-agent-use")

    if complexity_band == "multi-stage":
        caps.append("future-agent-use")

    # Deduplicate preserving order
    seen: set[str] = set()
    ordered: list[str] = []
    for c in caps:
        if c not in seen:
            seen.add(c)
            ordered.append(c)
    return ordered
