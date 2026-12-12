"""
Unified GitToolsService facade for Step 54.
"""
from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

from sovereign_backend.git_tools.branches import list_local_branches
from sovereign_backend.git_tools.diff import get_file_diff
from sovereign_backend.git_tools.git_discovery import discover_trusted_git
from sovereign_backend.git_tools.history import get_commit_history
from sovereign_backend.git_tools.locking import RepositoryLockManager
from sovereign_backend.git_tools.models import (
    GIT_POLICY_VERSION,
    GitRepositoryRecord,
    utc_now_iso,
)
from sovereign_backend.git_tools.proposals import GitProposalEngine
from sovereign_backend.git_tools.recovery import recover_git_operations_on_startup
from sovereign_backend.git_tools.repository import GitToolsRepository
from sovereign_backend.git_tools.repository_discovery import discover_git_repos_in_workspace
from sovereign_backend.git_tools.repository_validation import validate_local_repository
from sovereign_backend.git_tools.status import get_git_status, get_head_and_branch


class GitToolsService:
    def __init__(
        self,
        db_path: str | Path,
        *,
        workspace_tools_service: Any,
        git_sandbox_dir: Path | None = None,
    ) -> None:
        self.repo = GitToolsRepository(db_path)
        self.workspace_tools = workspace_tools_service
        self.locks = RepositoryLockManager(self.repo)
        self.git_sandbox_dir = git_sandbox_dir or (Path(db_path).parent / "git_sandbox")
        self.proposals = GitProposalEngine(
            repo=self.repo,
            workspace_tools_service=workspace_tools_service,
            locks=self.locks,
            git_sandbox_dir=self.git_sandbox_dir,
        )

    def recover_on_startup(self) -> int:
        return recover_git_operations_on_startup(self.repo)

    def discover_repositories(self, workspace_root_id: str) -> list[GitRepositoryRecord]:
        ws_root = self.workspace_tools.roots.require_active_root(workspace_root_id)
        ws_path = Path(ws_root.private_canonical_path)
        git_info = discover_trusted_git(workspace_root_path=ws_path)
        rel_repos = discover_git_repos_in_workspace(ws_path)
        results: list[GitRepositoryRecord] = []
        now = utc_now_iso()

        for rel in rel_repos:
            existing = self.repo.find_by_workspace_rel(workspace_root_id, rel)
            repo_path = (ws_path / rel).resolve() if rel else ws_path
            val = validate_local_repository(repo_path, workspace_root=ws_path)
            head: str | None = None
            branch: str | None = None
            if val.valid and git_info.available and git_info._private_path is not None:
                head, branch = get_head_and_branch(
                    git_executable=git_info._private_path,
                    repo_path=repo_path,
                    sandbox_home=self.proposals.sandbox_home,
                    empty_hooks_dir=self.proposals.empty_hooks_dir,
                )
            rec = GitRepositoryRecord(
                repository_id=existing.repository_id if existing else f"gitrepo_{uuid.uuid4().hex[:12]}",
                workspace_root_id=workspace_root_id,
                project_id=ws_root.project_id,
                workspace_id=ws_root.workspace_id,
                safe_name=ws_root.safe_name if not rel else f"{ws_root.safe_name}/{rel}",
                relative_repository_root=rel,
                repository_state=val.state if existing is None or existing.repository_state != "revoked" else "revoked",
                current_branch=branch,
                head_commit=head,
                git_version=git_info.version,
                policy_version=GIT_POLICY_VERSION,
                revision=existing.revision if existing else 1,
                created_at=existing.created_at if existing else now,
                updated_at=now,
                last_validated_at=now,
            )
            self.repo.upsert_repository(rec)
            results.append(rec)
        return results

    def validate_repository(self, repository_id: str) -> GitRepositoryRecord:
        rec = self.repo.get_repository(repository_id)
        if rec is None:
            raise LookupError(f"Repository '{repository_id}' not found.")
        if rec.repository_state == "revoked":
            return rec
        ws_root = self.workspace_tools.roots.require_active_root(rec.workspace_root_id)
        ws_path = Path(ws_root.private_canonical_path)
        repo_path = (ws_path / rec.relative_repository_root).resolve() if rec.relative_repository_root else ws_path
        val = validate_local_repository(repo_path, workspace_root=ws_path)
        head: str | None = None
        branch: str | None = None
        git_info = discover_trusted_git(workspace_root_path=ws_path)
        if val.valid and git_info.available and git_info._private_path is not None:
            head, branch = get_head_and_branch(
                git_executable=git_exe_or_none(git_info),
                repo_path=repo_path,
                sandbox_home=self.proposals.sandbox_home,
                empty_hooks_dir=self.proposals.empty_hooks_dir,
            )
        now = utc_now_iso()
        return self.repo.update_repository_state(
            repository_id,
            repository_state=val.state,
            current_branch=branch,
            head_commit=head,
            updated_at=now,
            last_validated_at=now,
        )

    def revoke_repository(self, repository_id: str, *, expected_revision: int) -> GitRepositoryRecord:
        rec = self.repo.get_repository(repository_id)
        if rec is None:
            raise LookupError(f"Repository '{repository_id}' not found.")
        return self.repo.update_repository_state(
            repository_id,
            repository_state="revoked",
            current_branch=rec.current_branch,
            head_commit=rec.head_commit,
            updated_at=utc_now_iso(),
            expected_revision=expected_revision,
        )

    def get_status(self, repository_id: str) -> dict[str, Any]:
        rec, repo_path, git_exe = self.proposals._resolve_active_repo(repository_id)
        entries = get_git_status(
            git_executable=git_exe,
            repo_path=repo_path,
            sandbox_home=self.proposals.sandbox_home,
            empty_hooks_dir=self.proposals.empty_hooks_dir,
        )
        return {"repository": rec.to_sanitized_dict(), "entries": entries}

    def get_diff(self, repository_id: str, *, relative_path: str, staged: bool = False) -> dict[str, Any]:
        _, repo_path, git_exe = self.proposals._resolve_active_repo(repository_id)
        return get_file_diff(
            git_executable=git_exe,
            repo_path=repo_path,
            relative_path=relative_path,
            staged=staged,
            sandbox_home=self.proposals.sandbox_home,
            empty_hooks_dir=self.proposals.empty_hooks_dir,
        )

    def list_branches(self, repository_id: str) -> list[dict[str, Any]]:
        _, repo_path, git_exe = self.proposals._resolve_active_repo(repository_id)
        return list_local_branches(
            git_executable=git_exe,
            repo_path=repo_path,
            sandbox_home=self.proposals.sandbox_home,
            empty_hooks_dir=self.proposals.empty_hooks_dir,
        )

    def list_history(self, repository_id: str, *, limit: int = 50) -> list[dict[str, Any]]:
        _, repo_path, git_exe = self.proposals._resolve_active_repo(repository_id)
        return get_commit_history(
            git_executable=git_exe,
            repo_path=repo_path,
            limit=limit,
            sandbox_home=self.proposals.sandbox_home,
            empty_hooks_dir=self.proposals.empty_hooks_dir,
        )


def git_exe_or_none(git_info: Any) -> Path:
    assert git_info._private_path is not None
    return git_info._private_path
