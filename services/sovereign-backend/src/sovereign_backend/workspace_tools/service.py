"""
Unified WorkspaceToolsService facade for Step 52.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

from sovereign_backend.workspace_tools.proposals import ProposalEngine
from sovereign_backend.workspace_tools.quarantine import restore_from_quarantine
from sovereign_backend.workspace_tools.read_tools import (
    workspace_list,
    workspace_read_text,
    workspace_stat,
)
from sovereign_backend.workspace_tools.repository import WorkspaceToolsRepository
from sovereign_backend.workspace_tools.rollback import rollback_change_operation
from sovereign_backend.workspace_tools.root_registry import WorkspaceRootRegistry
from sovereign_backend.workspace_tools.search_tools import workspace_search_text


class WorkspaceToolsService:
    def __init__(
        self,
        db_path: str | Path,
        *,
        sovereign_data_dir: Path | None = None,
        quarantine_dir: Path | None = None,
    ) -> None:
        self.repo = WorkspaceToolsRepository(db_path)
        self.roots = WorkspaceRootRegistry(self.repo, sovereign_data_dir=sovereign_data_dir)
        self.quarantine_dir = quarantine_dir or (Path(db_path).parent / "workspace_quarantine")
        self.proposals = ProposalEngine(
            repo=self.repo,
            roots=self.roots,
            quarantine_dir=self.quarantine_dir,
        )

    def list_dir(
        self,
        *,
        workspace_root_id: str,
        relative_path: str = "",
        maximum_depth: int = 1,
        include_hidden: bool = False,
    ) -> dict[str, Any]:
        root = self.roots.require_active_root(workspace_root_id)
        return workspace_list(
            root.private_canonical_path,
            relative_path=relative_path,
            maximum_depth=maximum_depth,
            include_hidden=include_hidden,
        )

    def stat(self, *, workspace_root_id: str, relative_path: str) -> dict[str, Any]:
        root = self.roots.require_active_root(workspace_root_id)
        return workspace_stat(root.private_canonical_path, relative_path=relative_path)

    def read_text(
        self,
        *,
        workspace_root_id: str,
        relative_path: str,
        start_line: int = 1,
        maximum_lines: int = 200,
        expected_revision_digest: str | None = None,
    ) -> dict[str, Any]:
        root = self.roots.require_active_root(workspace_root_id)
        return workspace_read_text(
            root.private_canonical_path,
            relative_path=relative_path,
            start_line=start_line,
            maximum_lines=maximum_lines,
            expected_revision_digest=expected_revision_digest,
        )

    def search_text(
        self,
        *,
        workspace_root_id: str,
        query: str,
        relative_path: str = "",
        case_sensitive: bool = True,
        extensions: list[str] | None = None,
    ) -> dict[str, Any]:
        root = self.roots.require_active_root(workspace_root_id)
        return workspace_search_text(
            root.private_canonical_path,
            query=query,
            relative_path=relative_path,
            case_sensitive=case_sensitive,
            extensions=extensions,
        )

    def rollback_change(
        self,
        *,
        change_operation_id: str,
        authorization_grant_id: str,
    ):
        return rollback_change_operation(
            repo=self.repo,
            roots=self.roots,
            change_operation_id=change_operation_id,
            authorization_grant_id=authorization_grant_id,
        )

    def restore_quarantined(self, *, quarantine_id: str, workspace_root_id: str):
        root = self.roots.require_active_root(workspace_root_id)
        return restore_from_quarantine(
            self.repo,
            quarantine_dir=self.quarantine_dir,
            quarantine_id=quarantine_id,
            root_canonical_path=root.private_canonical_path,
        )
