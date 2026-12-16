"""
Conversational and direct-answer response synthesis for Step 64.
"""
from __future__ import annotations

from sovereign_backend.agents.general_assistant.models import TaskMode


def synthesize_answer(
    *,
    mode: TaskMode,
    prompt: str,
    memory_snippets: list[str],
    rag_citations: list[dict[str, object]],
    high_risk_note: str | None,
    clarification_questions: list[str],
    plan_steps: list[dict[str, object]],
    specialist_note: str | None,
    tool_proposal_summary: str | None,
) -> tuple[str, str | None]:
    """Build a transparent, grounded, local-first answer and optional uncertainty note."""
    uncertainty_note: str | None = None

    if mode == TaskMode.POLICY_BLOCKED:
        return (
            "This request cannot be executed because it violates Sovereign AI Studio safety or capability boundaries.",
            "Blocked by active Step 64 policy rules.",
        )

    if mode == TaskMode.UNSUPPORTED:
        return (
            "This request is outside the supported capabilities of Sovereign General Assistant.",
            "Requested capability is not supported in Step 64.",
        )

    if mode == TaskMode.SPECIALIST_RECOMMENDATION and specialist_note:
        return (
            f"{specialist_note} Note: this specialist agent is currently unavailable in Step 64, "
            "and I will not impersonate it. I can help you clarify requirements or create an initial plan.",
            "Recommended specialist agent is not yet available.",
        )

    if mode == TaskMode.CLARIFICATION:
        q_text = "\n".join(f"- {q}" for q in clarification_questions)
        return (
            f"Before proceeding, could you clarify a few details?\n{q_text}",
            "Request is underspecified; awaiting user clarification.",
        )

    if mode == TaskMode.PLANNING:
        s_text = "\n".join(
            f"{s['step_number']}. {s['title']}: {s['summary']}" for s in plan_steps
        )
        text = f"Here is a structured local-first plan for your request:\n{s_text}"
        if high_risk_note:
            text = f"{high_risk_note}\n\n{text}"
        return text, uncertainty_note

    if mode == TaskMode.TOOL_PROPOSAL and tool_proposal_summary:
        return (
            f"I have prepared a safe tool proposal for your review: {tool_proposal_summary}. "
            "No action will run until you explicitly approve it.",
            None,
        )

    parts: list[str] = []
    if high_risk_note:
        parts.append(high_risk_note)

    if mode == TaskMode.RAG_ASSISTED:
        if rag_citations:
            cites = ", ".join(str(c.get("citation_label", "source")) for c in rag_citations)
            parts.append(f"Grounded response using approved local knowledge ({cites}).")
        else:
            parts.append("No matching evidence was found in the selected local knowledge collections.")
            uncertainty_note = "Insufficient local evidence to ground a definitive answer."

    if memory_snippets:
        parts.append(f"Applied {len(memory_snippets)} approved memory item(s) within policy bounds.")

    if not parts:
        parts.append(f"Local-first response prepared for: {prompt.strip()[:160]}")

    return "\n\n".join(parts), uncertainty_note
