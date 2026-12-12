"""
Workspace root registry for Step 52.
Stores private canonical paths in backend SQLite only; never returns them to renderer.
"""
from __future__ import annotations

import platform
import uuid
from pathlib import Path

from sovereign_backend.workspace_tools.models import (
    WORKSPACE_POLICY_VERSION,
    WorkspaceRootRecord,
    utc_now_iso,
)
from sovereign_backend.workspace_tools.repository import WorkspaceToolsRepository
from sovereign_backend.workspace_tools.root_validation import (
    WorkspaceRootValidationError,
    validate_candidate_root_path,
)


class WorkspaceRootRegistry:
    def __init__(
        self,
        repo: WorkspaceToolsRepository,
        *,
        sovereign_data_dir: Path | None = None,
    ) -> None:
        self.repo = repo
        self._sovereign_data_dir = sovereign_data_dir

    def register_root(
        self,
        *,
        project_id: str,
        workspace_id: str | None,
        safe_name: str,
        raw_path: str,
    ) -> WorkspaceRootRecord:
        existing = [
            r.private_canonical_path
            for r in self.repo.list_roots()
            if r.availability_state != "revoked"
        ]
        canonical = validate_candidate_root_path(
            raw_path,
            sovereign_data_dir=self._sovereign_data_dir,
            existing_root_paths=existing,
        )
        now = utc_now_iso()
        rec = WorkspaceRootRecord(
            workspace_root_id=f"wsroot_{uuid.uuid4().hex[:12]}",
            project_id=project_id,
            workspace_id=workspace_id,
            safe_name=(safe_name or canonical.name or "workspace")[:120],
            private_canonical_path=str(canonical),
            platform=platform.system().lower(),
            availability_state="active",
            policy_version=WORKSPACE_POLICY_VERSION,
            revision=1,
            created_at=now,
            updated_at=now,
            last_validated_at=now,
        )
        self.repo.create_root(rec)
        return rec

    def validate_root(self, workspace_root_id: str) -> WorkspaceRootRecord:
        root = self.repo.get_root(workspace_root_id)
        if root is None:
            raise LookupError(f"Workspace root '{workspace_root_id}' not found.")
        if root.availability_state == "revoked":
            return root
        now = utc_now_iso()
        p = Path(root.private_canonical_path)
        if not p.exists():
            return self.repo.update_root_state(
                workspace_root_id,
                availability_state="missing",
                updated_at=now,
                last_validated_at=now,
            )
        try:
            validate_candidate_root_path(
                root.private_canonical_path,
                sovereign_data_dir=self._sovereign_data_dir,
            )
            return self.repo.update_root_state(
                workspace_root_id,
                availability_state="active",
                updated_at=now,
                last_validated_at=now,
            )
        except WorkspaceRootValidationError:
            return self.repo.update_root_state(
                workspace_root_id,
                availability_state="invalid",
                updated_at=now,
                last_validated_at=now,
            )

    def revoke_root(self, workspace_root_id: str, *, expected_revision: int) -> WorkspaceRootRecord:
        root = self.repo.get_root(workspace_root_id)
        if root is None:
            raise LookupError(f"Workspace root '{workspace_root_id}' not found.")
        return self.repo.update_root_state(
            workspace_root_id,
            availability_state="revoked",
            updated_at=utc_now_iso(),
            expected_revision=expected_revision,
        )

    def require_active_root(self, workspace_root_id: str) -> WorkspaceRootRecord:
        root = self.validate_root(workspace_root_id)
        if root.availability_state != "active":
            raise PermissionError(
                f"Workspace root '{workspace_root_id}' is not active (state={root.availability_state})."
            )
        return root
