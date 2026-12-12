"""
Unified TerminalToolsService facade for Step 53.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sovereign_backend.terminal_tools.change_import import import_sandbox_changes_as_proposals
from sovereign_backend.terminal_tools.command_profiles import BUILTIN_COMMAND_PROFILES
from sovereign_backend.terminal_tools.process_supervisor import TerminalProcessSupervisor
from sovereign_backend.terminal_tools.recovery import recover_orphaned_terminal_executions
from sovereign_backend.terminal_tools.repository import TerminalToolsRepository
from sovereign_backend.terminal_tools.sandbox_registry import SandboxBackendRegistry


class TerminalToolsService:
    def __init__(
        self,
        db_path: str | Path,
        *,
        workspace_tools_service: Any,
        sandbox_work_dir: Path | None = None,
    ) -> None:
        self.repo = TerminalToolsRepository(db_path)
        self.sandbox_registry = SandboxBackendRegistry(self.repo)
        self.workspace_tools = workspace_tools_service
        self.supervisor = TerminalProcessSupervisor(
            repo=self.repo,
            sandbox_registry=self.sandbox_registry,
            workspace_tools_service=workspace_tools_service,
            sandbox_work_dir=sandbox_work_dir or (Path(db_path).parent / "sandbox_work"),
        )

    def recover_on_startup(self) -> int:
        self.sandbox_registry.probe_and_persist()
        return recover_orphaned_terminal_executions(self.repo)

    def list_command_profiles(self) -> list[dict[str, Any]]:
        return [p.to_dict() for p in BUILTIN_COMMAND_PROFILES.values()]

    def get_command_profile(self, profile_id: str) -> dict[str, Any] | None:
        p = BUILTIN_COMMAND_PROFILES.get(profile_id)
        return p.to_dict() if p else None

    def propose_import_changes(self, execution_id: str) -> list[dict[str, Any]]:
        cs = self.repo.get_change_set_by_execution(execution_id)
        if cs is None:
            raise LookupError(f"No sandbox change set found for execution '{execution_id}'.")
        changes = json.loads(cs.changes_json)
        if not changes:
            return []
        proposals = import_sandbox_changes_as_proposals(
            workspace_tools_service=self.workspace_tools,
            workspace_root_id=cs.workspace_root_id,
            changes=changes,
        )
        if proposals:
            self.repo.mark_change_set_imported(cs.change_set_id, proposals[0].change_proposal_id)
        return [
            {
                "change_proposal_id": p.change_proposal_id,
                "operation_kind": p.operation_kind,
                "safe_summary": p.safe_summary,
                "state": p.state,
            }
            for p in proposals
        ]
