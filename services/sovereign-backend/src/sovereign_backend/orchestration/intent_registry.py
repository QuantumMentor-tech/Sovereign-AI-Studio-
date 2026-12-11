"""
Static, versioned intent and subtype registry (Step 44).
Never dynamically creates subtypes from user input or uses agent/model names as intents.
"""
from __future__ import annotations

from sovereign_backend.orchestration.models import IntentCategory

INTENT_CATEGORIES: tuple[IntentCategory, ...] = (
    "general-conversation",
    "question-answering",
    "research",
    "coding",
    "writing",
    "editing",
    "summarization",
    "translation",
    "data-analysis",
    "planning",
    "business-communication",
    "email-assistance",
    "seo-marketing",
    "model-development",
    "dataset-work",
    "project-management",
    "system-configuration",
    "provider-configuration",
    "sensitive-data-handling",
    "unsupported",
    "unknown",
)

APPROVED_INTENT_SUBTYPES: frozenset[str] = frozenset(
    {
        "coding.debug",
        "coding.generate",
        "coding.review",
        "writing.long-form",
        "writing.short-form",
        "research.fact-finding",
        "research.comparison",
        "planning.project",
        "planning.task",
        "email.compose",
        "email.reply",
        "seo.keyword-analysis",
        "model-development.evaluate",
        "dataset-work.clean",
    }
)


def validate_intent_subtype(subtype: str | None) -> str | None:
    if subtype and subtype in APPROVED_INTENT_SUBTYPES:
        return subtype
    return None
