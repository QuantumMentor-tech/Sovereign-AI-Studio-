"""
Deterministic task-mode classifier for Step 64: Sovereign General Assistant.
"""
from __future__ import annotations

import re

from sovereign_backend.agents.general_assistant.clarification import needs_clarification
from sovereign_backend.agents.general_assistant.high_risk_policy import detect_high_risk_domain
from sovereign_backend.agents.general_assistant.models import HighRiskDomain, TaskMode
from sovereign_backend.agents.general_assistant.policy import detect_forbidden_action
from sovereign_backend.agents.general_assistant.specialist_recommendation import recommend_specialist

_PLAN_RE = re.compile(r"\b(plan|roadmap|steps\s+to|break\s+down|outline\s+a\s+workflow)\b", re.IGNORECASE)
_TOOL_RE = re.compile(r"\b(read\s+file|list\s+files|search\s+workspace|git\s+status|run\s+tool|inspect\s+workspace)\b", re.IGNORECASE)
_UNSUPPORTED_RE = re.compile(r"\b(generate\s+video|render\s+3d|train\s+model\s+weights|quantize\s+gguf)\b", re.IGNORECASE)
_DIRECT_ANSWER_RE = re.compile(r"\b(what\s+is|explain|summarize|define|how\s+does|why\s+does)\b", re.IGNORECASE)


def select_task_mode(
    *,
    prompt: str,
    requested_mode: TaskMode | None = None,
    allow_rag: bool = False,
    has_collections: bool = False,
    allow_project_memory: bool = False,
    has_project_id: bool = False,
    allow_session_memory: bool = True,
    allow_long_term_memory: bool = False,
    allow_tool_proposals: bool = True,
) -> tuple[TaskMode, list[TaskMode], float, str, HighRiskDomain | None, bool]:
    """
    Return (selected_mode, candidate_modes, confidence, rationale_code, high_risk_domain, requires_human_approval).
    """
    high_risk = detect_high_risk_domain(prompt)

    forbidden = detect_forbidden_action(prompt)
    if forbidden is not None:
        return (
            TaskMode.POLICY_BLOCKED,
            [TaskMode.POLICY_BLOCKED],
            0.99,
            f"forbidden_action:{forbidden}",
            high_risk,
            False,
        )

    if _UNSUPPORTED_RE.search(prompt):
        return (
            TaskMode.UNSUPPORTED,
            [TaskMode.UNSUPPORTED],
            0.95,
            "unsupported_capability",
            high_risk,
            False,
        )

    specialist = recommend_specialist(prompt)
    if specialist is not None:
        return (
            TaskMode.SPECIALIST_RECOMMENDATION,
            [TaskMode.SPECIALIST_RECOMMENDATION, TaskMode.PLANNING],
            0.92,
            f"specialist_recommended:{specialist.specialist_id}",
            high_risk,
            False,
        )

    if requested_mode is not None:
        return (
            requested_mode,
            [requested_mode],
            0.95,
            "explicit_requested_mode",
            high_risk,
            requested_mode == TaskMode.TOOL_PROPOSAL,
        )

    if needs_clarification(prompt):
        return (
            TaskMode.CLARIFICATION,
            [TaskMode.CLARIFICATION, TaskMode.CONVERSATION],
            0.88,
            "underspecified_prompt",
            high_risk,
            False,
        )

    if allow_tool_proposals and _TOOL_RE.search(prompt):
        return (
            TaskMode.TOOL_PROPOSAL,
            [TaskMode.TOOL_PROPOSAL, TaskMode.PLANNING],
            0.90,
            "safe_tool_proposal_matched",
            high_risk,
            True,
        )

    if _PLAN_RE.search(prompt):
        return (
            TaskMode.PLANNING,
            [TaskMode.PLANNING, TaskMode.DIRECT_ANSWER],
            0.90,
            "planning_intent_matched",
            high_risk,
            False,
        )

    if allow_rag and has_collections:
        return (
            TaskMode.RAG_ASSISTED,
            [TaskMode.RAG_ASSISTED, TaskMode.DIRECT_ANSWER],
            0.89,
            "approved_rag_collections",
            high_risk,
            False,
        )

    if allow_project_memory and has_project_id:
        return (
            TaskMode.PROJECT_ASSISTED,
            [TaskMode.PROJECT_ASSISTED, TaskMode.MEMORY_ASSISTED],
            0.85,
            "approved_project_context",
            high_risk,
            False,
        )

    if allow_long_term_memory or (allow_session_memory and "remember" in prompt.lower()):
        return (
            TaskMode.MEMORY_ASSISTED,
            [TaskMode.MEMORY_ASSISTED, TaskMode.CONVERSATION],
            0.82,
            "approved_memory_context",
            high_risk,
            False,
        )

    if _DIRECT_ANSWER_RE.search(prompt):
        return (
            TaskMode.DIRECT_ANSWER,
            [TaskMode.DIRECT_ANSWER, TaskMode.CONVERSATION],
            0.86,
            "direct_question_matched",
            high_risk,
            False,
        )

    return (
        TaskMode.CONVERSATION,
        [TaskMode.CONVERSATION, TaskMode.DIRECT_ANSWER],
        0.80,
        "general_conversation_default",
        high_risk,
        False,
    )
