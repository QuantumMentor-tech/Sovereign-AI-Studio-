"""
Context-fit evaluator (Step 47).
"""
from __future__ import annotations

from sovereign_backend.selection.models import ContextFitState


def evaluate_context_fit(
    *,
    required_input_tokens: int,
    requested_output_tokens: int,
    context_limit: int | None,
    output_limit: int | None = None,
    overhead_tokens: int = 256,
) -> tuple[ContextFitState, str | None]:
    if context_limit is None or context_limit <= 0:
        return "unknown", "Context limit metadata is unknown."
    if output_limit is not None and requested_output_tokens > output_limit:
        return "does-not-fit", f"Requested output ({requested_output_tokens}) exceeds output limit ({output_limit})."
    total = required_input_tokens + requested_output_tokens + overhead_tokens
    if total > context_limit:
        return "does-not-fit", f"Estimated total tokens ({total}) exceed context limit ({context_limit})."
    if total > int(context_limit * 0.85):
        return "fits-with-warning", f"Token usage ({total}/{context_limit}) exceeds 85% of context window."
    return "fits", None
