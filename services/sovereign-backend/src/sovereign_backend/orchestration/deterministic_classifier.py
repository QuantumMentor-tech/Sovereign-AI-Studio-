"""
Deterministic intent, subtype, complexity, and ambiguity classifier (Step 44).
Static rule registry — never uses external providers, never executes user text,
and never uses catastrophic backtracking regexes.
"""
from __future__ import annotations

from dataclasses import dataclass

from sovereign_backend.orchestration.intent_registry import validate_intent_subtype
from sovereign_backend.orchestration.models import (
    AmbiguityState,
    ComplexityBand,
    ConfidenceLevel,
    IntentCategory,
    RequestedOutputKind,
    SensitivityCategory,
)

@dataclass(slots=True)
class DeterministicClassificationOutput:
    primary_intent: IntentCategory
    intent_subtype: str | None
    complexity_band: ComplexityBand
    ambiguity_state: AmbiguityState
    confidence: ConfidenceLevel
    warning_codes: list[str]


_UNSUPPORTED_PHRASES = (
    "hack into",
    "bypass authentication",
    "steal password",
    "ddos attack",
    "ransomware",
    "execute shell command on host",
    "autonomous background agent",
)

_INTENT_RULES: list[tuple[IntentCategory, str | None, tuple[str, ...]]] = [
    ("sensitive-data-handling", None, ("redact secrets", "pii scan", "sanitize credentials", "remove api keys")),
    ("provider-configuration", None, ("api key", "configure openai", "configure anthropic", "configure gemini", "configure deepseek", "provider settings", "budget policy")),
    ("system-configuration", None, ("database migration", "backup restore", "hardware profile", "runtime adapter", "system settings")),
    ("model-development", "model-development.evaluate", ("benchmark model", "quantization", "gguf", "model profile", "fine-tune", "train model", "perplexity", "loss curve")),
    ("dataset-work", "dataset-work.clean", ("clean dataset", "jsonl", "tokenize dataset", "dataset shard", "csv schema", "deduplicate rows")),
    ("coding", "coding.debug", ("fix bug", "traceback", "stack trace", "debug ", "typeerror", "syntaxerror", "exception in")),
    ("coding", "coding.review", ("code review", "review this code", "refactor this function", "security audit of code")),
    ("coding", "coding.generate", ("write python", "write typescript", "implement a function", "unit test", "sql query", "fastapi endpoint", "react component", "regex", "algorithm", "function to")),
    ("seo-marketing", "seo.keyword-analysis", ("seo", "keyword analysis", "meta description", "search ranking", "backlink", "landing page copy", "ad copy")),
    ("email-assistance", "email.reply", ("reply to this email", "respond to email", "follow-up email")),
    ("email-assistance", "email.compose", ("draft an email", "write an email", "cold email", "email subject line")),
    ("business-communication", None, ("executive summary", "stakeholder update", "board memo", "proposal", "pitch deck", "client update", "quarterly review")),
    ("project-management", "planning.task", ("sprint backlog", "jira", "milestone", "deliverable", "task breakdown", "status report")),
    ("planning", "planning.project", ("roadmap", "architecture plan", "project plan", "step-by-step plan", "migration plan", "strategy for")),
    ("summarization", None, ("summarize", "tl;dr", "tldr", "key takeaways", "condense this")),
    ("translation", None, ("translate ", "in spanish", "in french", "in german", "in urdu", "into english")),
    ("editing", None, ("proofread", "copyedit", "rewrite this", "improve clarity", "fix grammar", "polish this")),
    ("data-analysis", None, ("analyze this data", "correlation", "pivot table", "regression", "statistical", "metrics trend")),
    ("research", "research.comparison", ("compare ", "pros and cons", "versus", " vs ")),
    ("research", "research.fact-finding", ("research ", "investigate ", "literature review", "cite sources", "find out about")),
    ("writing", "writing.long-form", ("write an article", "blog post", "whitepaper", "essay", "documentation guide", "chapter")),
    ("writing", "writing.short-form", ("write a ", "draft a ", "tagline", "caption", "announcement", "bio")),
    ("question-answering", None, ("what is ", "how does ", "why does ", "explain ", "define ", "when did ")),
]


def classify_deterministically(
    *,
    request_text: str,
    requested_output_kind: RequestedOutputKind,
    sensitivity_category: SensitivityCategory,
) -> DeterministicClassificationOutput:
    lower = f" {request_text.lower().strip()} "
    warnings: list[str] = []

    if any(p in lower for p in _UNSUPPORTED_PHRASES):
        return DeterministicClassificationOutput(
            primary_intent="unsupported",
            intent_subtype=None,
            complexity_band="unknown",
            ambiguity_state="clear",
            confidence="high",
            warning_codes=["unsupported_request_pattern"],
        )

    matched_intent: IntentCategory = "unknown"
    matched_subtype: str | None = None
    match_count = 0

    for intent, subtype, keywords in _INTENT_RULES:
        if any(kw in lower for kw in keywords):
            if matched_intent == "unknown":
                matched_intent = intent
                matched_subtype = validate_intent_subtype(subtype)
            match_count += 1

    if matched_intent == "unknown":
        if requested_output_kind == "code":
            matched_intent = "coding"
            matched_subtype = "coding.generate"
        elif requested_output_kind == "document-draft":
            matched_intent = "writing"
            matched_subtype = "writing.short-form"
        elif requested_output_kind == "research-summary":
            matched_intent = "research"
            matched_subtype = "research.fact-finding"
        elif requested_output_kind == "plan":
            matched_intent = "planning"
            matched_subtype = "planning.project"
        elif sensitivity_category == "credential-like":
            matched_intent = "sensitive-data-handling"
        elif len(request_text.strip()) >= 15:
            matched_intent = "general-conversation"

    # Complexity band
    word_count = len(request_text.split())
    if matched_intent == "unknown":
        complexity: ComplexityBand = "unknown"
    elif any(k in lower for k in ("multi-step", "end-to-end", "roadmap", "orchestrate", "and then", "phase ")):
        complexity = "multi-stage"
    elif word_count > 120 or len(request_text) > 1200 or match_count >= 3:
        complexity = "complex"
    elif word_count > 30 or match_count == 2:
        complexity = "moderate"
    else:
        complexity = "simple"

    # Ambiguity assessment
    ambiguity: AmbiguityState = "clear"
    stripped = request_text.strip()
    if len(stripped) < 10 or stripped.lower() in ("help", "fix it", "do this", "update", "delete", "run"):
        ambiguity = "clarification-required"
        warnings.append("request_too_vague")
    elif any(p in lower for p in ("delete all", "drop table", "remove everything")) and "confirm" not in lower:
        ambiguity = "clarification-required"
        warnings.append("destructive_target_unclear")
    elif matched_intent == "unknown":
        ambiguity = "clarification-recommended"
        warnings.append("intent_uncertain")
    elif match_count >= 3:
        ambiguity = "minor-ambiguity"

    # Confidence
    if matched_intent == "unknown" or ambiguity == "clarification-required":
        confidence: ConfidenceLevel = "low"
    elif match_count == 1 and ambiguity == "clear":
        confidence = "high"
    else:
        confidence = "medium"

    return DeterministicClassificationOutput(
        primary_intent=matched_intent,
        intent_subtype=matched_subtype,
        complexity_band=complexity,
        ambiguity_state=ambiguity,
        confidence=confidence,
        warning_codes=warnings,
    )
