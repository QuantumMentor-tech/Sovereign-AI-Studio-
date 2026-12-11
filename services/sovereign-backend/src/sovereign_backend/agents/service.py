"""
Agent & Skill Registry Service (Phase 8 Step 46).
Initializes built-in manifests, verifies checksums, manages enable/disable
and declarative skill assignments. Never executes agents or skills.
"""
from __future__ import annotations

from pathlib import Path

from sovereign_backend.agents.agent_registry import AgentRegistry
from sovereign_backend.agents.compatibility import (
    evaluate_agent_compatibility,
    evaluate_skill_compatibility,
)
from sovereign_backend.agents.manifest_checksums import compute_manifest_checksum
from sovereign_backend.agents.manifest_loader import load_builtin_manifests
from sovereign_backend.agents.manifest_validation import (
    validate_agent_manifest,
    validate_skill_manifest,
)
from sovereign_backend.agents.models import (
    AgentDefinitionRecord,
    AgentSkillAssignmentRecord,
    AssignmentType,
    CompatibilityEvaluationRecord,
    SkillDefinitionRecord,
)
from sovereign_backend.agents.repository import AgentRegistryRepository
from sovereign_backend.agents.skill_registry import SkillRegistry


class AgentRegistryService:
    def __init__(
        self,
        db_path: Path | str,
        *,
        busy_timeout_ms: int = 5000,
        manifests_root: Path | None = None,
    ) -> None:
        self._db_path = Path(db_path)
        self._repo = AgentRegistryRepository(self._db_path, busy_timeout_ms=busy_timeout_ms)
        self.agents = AgentRegistry(self._repo)
        self.skills = SkillRegistry(self._repo)
        self._manifests_root = manifests_root
        self.healthy: bool = False
        self.health_error: str | None = None
        self.initialize_builtin_registry()

    def initialize_builtin_registry(self) -> None:
        try:
            agent_manifests, skill_manifests = load_builtin_manifests(self._manifests_root)
            for sm in skill_manifests:
                valid, _errs = validate_skill_manifest(sm)
                checksum = compute_manifest_checksum(sm)
                self._repo.upsert_builtin_skill(manifest=sm, checksum=checksum, valid=valid)

            for am in agent_manifests:
                valid, _errs = validate_agent_manifest(am)
                checksum = compute_manifest_checksum(am)
                self._repo.upsert_builtin_agent(manifest=am, checksum=checksum, valid=valid)

            # Seed required & optional built-in skill assignments
            for am in agent_manifests:
                aid = str(am["agent_id"])
                aver = str(am["implementation_version"])
                for sid in am.get("required_skills", []):  # type: ignore[attr-defined]
                    sk = self._repo.get_skill(str(sid))
                    if sk is not None:
                        self._repo.ensure_assignment(
                            agent_id=aid,
                            agent_version=aver,
                            skill_id=sk.skill_id,
                            skill_version=sk.current_version,
                            assignment_type="required",
                        )
                for sid in am.get("optional_skills", []):  # type: ignore[attr-defined]
                    sk = self._repo.get_skill(str(sid))
                    if sk is not None:
                        self._repo.ensure_assignment(
                            agent_id=aid,
                            agent_version=aver,
                            skill_id=sk.skill_id,
                            skill_version=sk.current_version,
                            assignment_type="optional",
                        )
            self.healthy = True
            self.health_error = None
        except Exception as exc:
            self.healthy = False
            self.health_error = str(exc)
            raise

    def get_agent_compatibility(self, agent_id: str) -> CompatibilityEvaluationRecord:
        agent = self.agents.get_agent(agent_id)
        if agent is None:
            raise LookupError(f"Agent '{agent_id}' not found.")
        assignments = self._repo.list_assignments_for_agent(agent_id)
        assigned_skills: list[SkillDefinitionRecord] = []
        for a in assignments:
            sk = self.skills.get_skill(a.skill_id)
            if sk is not None:
                assigned_skills.append(sk)
        return evaluate_agent_compatibility(agent, assigned_skills)

    def get_skill_compatibility(self, skill_id: str) -> CompatibilityEvaluationRecord:
        skill = self.skills.get_skill(skill_id)
        if skill is None:
            raise LookupError(f"Skill '{skill_id}' not found.")
        return evaluate_skill_compatibility(skill)

    def enable_agent(
        self, agent_id: str, *, confirm_high_risk: bool = False
    ) -> AgentDefinitionRecord:
        agent = self.agents.get_agent(agent_id)
        if agent is None:
            raise LookupError(f"Agent '{agent_id}' not found.")
        if agent.status == "invalid":
            raise ValueError("Invalid agent manifest cannot be enabled.")
        if agent.risk_level in ("high", "critical") and not confirm_high_risk:
            raise ValueError(
                f"Agent '{agent_id}' has '{agent.risk_level}' risk and requires confirm_high_risk=true."
            )
        compat = self.get_agent_compatibility(agent_id)
        if compat.result == "incompatible":
            raise ValueError(f"Agent '{agent_id}' is incompatible: {'; '.join(compat.reasons)}")
        updated = self._repo.set_agent_enabled(agent_id=agent_id, enabled=True)
        assert updated is not None
        return updated

    def disable_agent(self, agent_id: str) -> AgentDefinitionRecord:
        agent = self.agents.get_agent(agent_id)
        if agent is None:
            raise LookupError(f"Agent '{agent_id}' not found.")
        updated = self._repo.set_agent_enabled(agent_id=agent_id, enabled=False)
        assert updated is not None
        return updated

    def list_agent_skills(self, agent_id: str) -> list[AgentSkillAssignmentRecord]:
        if self.agents.get_agent(agent_id) is None:
            raise LookupError(f"Agent '{agent_id}' not found.")
        return self._repo.list_assignments_for_agent(agent_id)

    def assign_skill(
        self,
        *,
        agent_id: str,
        skill_id: str,
        assignment_type: AssignmentType = "optional",
    ) -> AgentSkillAssignmentRecord:
        agent = self.agents.get_agent(agent_id)
        if agent is None:
            raise LookupError(f"Agent '{agent_id}' not found.")
        skill = self.skills.get_skill(skill_id)
        if skill is None:
            raise LookupError(f"Skill '{skill_id}' not found.")
        compat = evaluate_skill_compatibility(skill, agent)
        if compat.result == "incompatible":
            raise ValueError(f"Incompatible assignment: {'; '.join(compat.reasons)}")
        return self._repo.ensure_assignment(
            agent_id=agent_id,
            agent_version=agent.current_version,
            skill_id=skill_id,
            skill_version=skill.current_version,
            assignment_type=assignment_type,
        )

    def unassign_skill(self, *, agent_id: str, skill_id: str) -> bool:
        agent = self.agents.get_agent(agent_id)
        if agent is None:
            raise LookupError(f"Agent '{agent_id}' not found.")
        req_skills = set(str(s) for s in (agent.manifest.get("required_skills") or []))  # type: ignore[union-attr]
        if skill_id in req_skills:
            raise ValueError(f"Required skill '{skill_id}' cannot be unassigned from '{agent_id}'.")
        return self._repo.remove_assignment(agent_id=agent_id, skill_id=skill_id)
