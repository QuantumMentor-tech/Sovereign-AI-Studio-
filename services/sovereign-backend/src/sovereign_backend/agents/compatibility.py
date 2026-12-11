"""
Agent and Skill compatibility evaluator (Step 46).
"""
from __future__ import annotations

from sovereign_backend.agents.models import (
    AgentDefinitionRecord,
    CompatibilityEvaluationRecord,
    CompatibilityResult,
    SkillDefinitionRecord,
)

_RISK_ORDER = {"low": 1, "moderate": 2, "high": 3, "critical": 4}


def evaluate_agent_compatibility(
    agent: AgentDefinitionRecord,
    assigned_skills: list[SkillDefinitionRecord],
) -> CompatibilityEvaluationRecord:
    reasons: list[str] = []
    warnings: list[str] = []

    if agent.status == "invalid":
        reasons.append("Agent manifest failed validation.")
    if agent.status == "deprecated":
        reasons.append("Agent definition is deprecated.")

    req_skills = set(str(s) for s in (agent.manifest.get("required_skills") or []))  # type: ignore[union-attr]
    assigned_ids = {s.skill_id for s in assigned_skills}
    missing = sorted(req_skills - assigned_ids)
    if missing:
        reasons.append(f"Missing required skills: {', '.join(missing)}.")

    agent_perms = set(str(p) for p in (agent.manifest.get("permission_profile") or []))  # type: ignore[union-attr]
    for skill in assigned_skills:
        if skill.status in ("invalid", "deprecated"):
            reasons.append(f"Assigned skill '{skill.skill_id}' is {skill.status}.")
        elif skill.status == "future":
            warnings.append(f"Skill '{skill.skill_id}' has 'future' availability until execution runtime exists.")
        s_perms = set(str(p) for p in (skill.manifest.get("required_permissions") or []))  # type: ignore[union-attr]
        extra = sorted(s_perms - agent_perms)
        if extra:
            reasons.append(f"Skill '{skill.skill_id}' requires permissions not declared by agent: {', '.join(extra)}.")

    if reasons:
        result: CompatibilityResult = "incompatible"
    elif warnings:
        result = "compatible-with-warning"
    else:
        result = "compatible"

    return CompatibilityEvaluationRecord(
        entity_kind="agent",
        entity_id=agent.agent_id,
        result=result,
        reasons=reasons,
        warnings=warnings,
    )


def evaluate_skill_compatibility(
    skill: SkillDefinitionRecord,
    agent: AgentDefinitionRecord | None = None,
) -> CompatibilityEvaluationRecord:
    reasons: list[str] = []
    warnings: list[str] = []

    if skill.status in ("invalid", "deprecated"):
        reasons.append(f"Skill '{skill.skill_id}' is {skill.status}.")
    elif skill.status == "future":
        warnings.append(f"Skill '{skill.skill_id}' is marked 'future' (non-executable in Step 46).")

    if agent is not None:
        supported_cats = set(str(c) for c in (skill.manifest.get("supported_agent_categories") or []))  # type: ignore[union-attr]
        if supported_cats and agent.agent_category not in supported_cats:
            reasons.append(
                f"Skill category '{skill.skill_category}' does not support agent category '{agent.agent_category}'."
            )
        agent_perms = set(str(p) for p in (agent.manifest.get("permission_profile") or []))  # type: ignore[union-attr]
        s_perms = set(str(p) for p in (skill.manifest.get("required_permissions") or []))  # type: ignore[union-attr]
        missing_perms = sorted(s_perms - agent_perms)
        if missing_perms:
            reasons.append(f"Agent lacks required skill permissions: {', '.join(missing_perms)}.")
        if _RISK_ORDER.get(skill.risk_level, 2) > _RISK_ORDER.get(agent.risk_level, 2):
            warnings.append(f"Skill risk '{skill.risk_level}' exceeds agent risk '{agent.risk_level}'.")

    if reasons:
        result: CompatibilityResult = "incompatible"
    elif warnings:
        result = "compatible-with-warning"
    else:
        result = "compatible"

    return CompatibilityEvaluationRecord(
        entity_kind="skill",
        entity_id=skill.skill_id,
        result=result,
        reasons=reasons,
        warnings=warnings,
    )
