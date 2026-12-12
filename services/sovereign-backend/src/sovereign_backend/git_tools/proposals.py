"""
Two-phase Git operation proposal and execution engine for Step 54.
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from sovereign_backend.git_tools.branches import list_local_branches, validate_local_branch_name
from sovereign_backend.git_tools.commits import (
    check_local_author_identity,
    execute_commit,
    validate_commit_message,
)
from sovereign_backend.git_tools.filter_policy import assert_no_custom_filters
from sovereign_backend.git_tools.git_discovery import discover_trusted_git
from sovereign_backend.git_tools.git_invocation import run_safe_git
from sovereign_backend.git_tools.locking import RepositoryLockManager
from sovereign_backend.git_tools.models import (
    PROPOSAL_EXPIRATION_MINUTES,
    GitOperationRecord,
    GitProposalRecord,
    utc_now_iso,
)
from sovereign_backend.git_tools.repository import GitToolsRepository
from sovereign_backend.git_tools.repository_validation import validate_local_repository
from sovereign_backend.git_tools.revert import execute_local_revert
from sovereign_backend.git_tools.staging import (
    execute_stage,
    execute_unstage,
    validate_stage_paths,
)
from sovereign_backend.git_tools.status import get_git_status, get_head_and_branch


def _expires_iso() -> str:
    return (datetime.now(timezone.utc) + timedelta(minutes=PROPOSAL_EXPIRATION_MINUTES)).isoformat()


class GitProposalEngine:
    def __init__(
        self,
        *,
        repo: GitToolsRepository,
        workspace_tools_service: Any,
        locks: RepositoryLockManager,
        git_sandbox_dir: Path,
    ) -> None:
        self.repo = repo
        self.workspace_tools = workspace_tools_service
        self.locks = locks
        self.git_sandbox_dir = git_sandbox_dir
        self.sandbox_home = git_sandbox_dir / "home"
        self.empty_hooks_dir = git_sandbox_dir / "empty_hooks"

    def _resolve_active_repo(self, repository_id: str) -> tuple[Any, Path, Path]:
        rec = self.repo.get_repository(repository_id)
        if rec is None:
            raise LookupError(f"Repository '{repository_id}' not found.")
        if rec.repository_state == "revoked":
            raise PermissionError(f"Repository '{repository_id}' access is revoked.")
        ws_root = self.workspace_tools.roots.require_active_root(rec.workspace_root_id)
        ws_path = Path(ws_root.private_canonical_path)
        repo_path = (ws_path / rec.relative_repository_root).resolve() if rec.relative_repository_root else ws_path
        val = validate_local_repository(repo_path, workspace_root=ws_path)
        if not val.valid:
            raise ValueError(f"Repository '{repository_id}' is not active: {'; '.join(val.reasons)}")
        git_info = discover_trusted_git(workspace_root_path=ws_path)
        if not git_info.available or git_info._private_path is None:
            raise RuntimeError("Trusted Git executable is unavailable.")
        return rec, repo_path, git_info._private_path

    def propose(
        self,
        *,
        repository_id: str,
        operation_kind: str,
        payload: dict[str, Any],
    ) -> GitProposalRecord:
        rec, repo_path, git_exe = self._resolve_active_repo(repository_id)
        assert_no_custom_filters(repo_path)
        head, branch = get_head_and_branch(
            git_executable=git_exe,
            repo_path=repo_path,
            sandbox_home=self.sandbox_home,
            empty_hooks_dir=self.empty_hooks_dir,
        )

        if operation_kind == "stage":
            clean_paths = validate_stage_paths(repo_path, list(payload.get("relative_paths") or []))
            summary = f"Stage {len(clean_paths)} file(s)"
            perms = ["git.index.write", "git.operation.apply"]
            risk = "moderate"
            payload = {"relative_paths": clean_paths}
        elif operation_kind == "unstage":
            clean_paths = validate_stage_paths(repo_path, list(payload.get("relative_paths") or []))
            summary = f"Unstage {len(clean_paths)} file(s)"
            perms = ["git.index.write", "git.operation.apply"]
            risk = "moderate"
            payload = {"relative_paths": clean_paths}
        elif operation_kind == "create-branch":
            bname = validate_local_branch_name(str(payload.get("branch_name", "")))
            existing = {b["name"] for b in list_local_branches(git_executable=git_exe, repo_path=repo_path, sandbox_home=self.sandbox_home, empty_hooks_dir=self.empty_hooks_dir)}
            if bname in existing:
                raise ValueError(f"Branch '{bname}' already exists.")
            summary = f"Create local branch '{bname}'"
            perms = ["git.branch.create", "git.operation.apply"]
            risk = "moderate"
            payload = {"branch_name": bname}
        elif operation_kind == "switch-branch":
            bname = validate_local_branch_name(str(payload.get("branch_name", "")))
            existing = {b["name"] for b in list_local_branches(git_executable=git_exe, repo_path=repo_path, sandbox_home=self.sandbox_home, empty_hooks_dir=self.empty_hooks_dir)}
            if bname not in existing:
                raise ValueError(f"Local branch '{bname}' does not exist.")
            summary = f"Switch to local branch '{bname}'"
            perms = ["git.branch.switch", "git.operation.apply"]
            risk = "high"
            payload = {"branch_name": bname}
        elif operation_kind == "commit":
            subj, body = validate_commit_message(str(payload.get("commit_subject", "")), str(payload.get("commit_body", "")))
            check_local_author_identity(
                git_executable=git_exe,
                repo_path=repo_path,
                sandbox_home=self.sandbox_home,
                empty_hooks_dir=self.empty_hooks_dir,
            )
            entries = get_git_status(
                git_executable=git_exe,
                repo_path=repo_path,
                sandbox_home=self.sandbox_home,
                empty_hooks_dir=self.empty_hooks_dir,
            )
            if not any(e["index_state"] not in {" ", "?"} for e in entries):
                raise ValueError("No staged changes to commit.")
            summary = f"Commit: {subj}"
            perms = ["git.commit.create", "git.operation.apply"]
            risk = "high"
            payload = {"commit_subject": subj, "commit_body": body}
        elif operation_kind == "revert-commit":
            cid = str(payload.get("commit_id", "")).strip()
            if not cid or len(cid) > 64:
                raise ValueError("Invalid commit_id.")
            summary = f"Revert local commit {cid[:12]}"
            perms = ["git.commit.revert", "git.operation.apply"]
            risk = "high"
            payload = {"commit_id": cid}
        else:
            raise ValueError(f"Unsupported Git operation_kind '{operation_kind}'.")

        now = utc_now_iso()
        prop = GitProposalRecord(
            proposal_id=f"gitprop_{uuid.uuid4().hex[:12]}",
            repository_id=repository_id,
            operation_kind=operation_kind,
            state="awaiting-approval",
            safe_summary=summary,
            expected_head=head,
            expected_branch=branch,
            expected_repo_revision=rec.revision,
            payload_json=json.dumps(payload),
            preview_json=json.dumps({"head": head, "branch": branch, "hooks_disabled": True, "remote_action": "none"}),
            risk_level=risk,
            required_permissions_json=json.dumps(perms),
            expires_at=_expires_iso(),
            revision=1,
            created_at=now,
            updated_at=now,
        )
        self.repo.create_proposal(prop)
        return prop

    def approve_proposal(self, proposal_id: str, *, expected_revision: int) -> GitProposalRecord:
        prop = self.repo.get_proposal(proposal_id)
        if prop is None:
            raise LookupError(f"Git proposal '{proposal_id}' not found.")
        if prop.state != "awaiting-approval":
            raise ValueError(f"Proposal '{proposal_id}' cannot be approved from state '{prop.state}'.")
        if datetime.fromisoformat(prop.expires_at) < datetime.now(timezone.utc):
            self.repo.update_proposal_state(proposal_id, state="expired", expected_revision=prop.revision, updated_at=utc_now_iso())
            raise ValueError(f"Proposal '{proposal_id}' has expired.")
        return self.repo.update_proposal_state(
            proposal_id,
            state="approved",
            expected_revision=expected_revision,
            updated_at=utc_now_iso(),
        )

    def reject_proposal(self, proposal_id: str, *, expected_revision: int) -> GitProposalRecord:
        prop = self.repo.get_proposal(proposal_id)
        if prop is None:
            raise LookupError(f"Git proposal '{proposal_id}' not found.")
        if prop.state != "awaiting-approval":
            raise ValueError(f"Proposal '{proposal_id}' cannot be rejected from state '{prop.state}'.")
        return self.repo.update_proposal_state(
            proposal_id,
            state="rejected",
            expected_revision=expected_revision,
            updated_at=utc_now_iso(),
        )

    def apply_proposal(
        self,
        *,
        proposal_id: str,
        expected_revision: int,
        authorization_grant_id: str,
    ) -> GitOperationRecord:
        prop = self.repo.get_proposal(proposal_id)
        if prop is None:
            raise LookupError(f"Git proposal '{proposal_id}' not found.")
        if prop.state != "approved":
            raise ValueError(f"Git proposal '{proposal_id}' must be approved before apply (state={prop.state}).")
        if prop.revision != expected_revision:
            raise ValueError("Git proposal revision mismatch.")
        if datetime.fromisoformat(prop.expires_at) < datetime.now(timezone.utc):
            raise ValueError(f"Git proposal '{proposal_id}' has expired.")

        rec, repo_path, git_exe = self._resolve_active_repo(prop.repository_id)
        cur_head, cur_branch = get_head_and_branch(
            git_executable=git_exe,
            repo_path=repo_path,
            sandbox_home=self.sandbox_home,
            empty_hooks_dir=self.empty_hooks_dir,
        )
        if cur_head != prop.expected_head:
            raise ValueError("Repository HEAD changed since proposal was created.")

        op_id = f"gitop_{uuid.uuid4().hex[:12]}"
        self.locks.acquire(prop.repository_id, op_id)
        now = utc_now_iso()
        op = GitOperationRecord(
            operation_id=op_id,
            proposal_id=prop.proposal_id,
            repository_id=prop.repository_id,
            operation_kind=prop.operation_kind,
            state="running",
            authorization_grant_id=authorization_grant_id,
            pre_head=cur_head,
            post_head=None,
            failure_code=None,
            recovery_guidance=None,
            started_at=now,
            completed_at=None,
            created_at=now,
        )
        self.repo.create_operation(op)
        payload = json.loads(prop.payload_json)

        try:
            if prop.operation_kind == "stage":
                execute_stage(
                    git_executable=git_exe,
                    repo_path=repo_path,
                    relative_paths=payload["relative_paths"],
                    sandbox_home=self.sandbox_home,
                    empty_hooks_dir=self.empty_hooks_dir,
                )
            elif prop.operation_kind == "unstage":
                execute_unstage(
                    git_executable=git_exe,
                    repo_path=repo_path,
                    relative_paths=payload["relative_paths"],
                    sandbox_home=self.sandbox_home,
                    empty_hooks_dir=self.empty_hooks_dir,
                )
            elif prop.operation_kind == "create-branch":
                res = run_safe_git(
                    git_executable=git_exe,
                    repo_path=repo_path,
                    subcommand="branch",
                    args=[payload["branch_name"]],
                    sandbox_home=self.sandbox_home,
                    empty_hooks_dir=self.empty_hooks_dir,
                )
                if res.returncode != 0:
                    raise RuntimeError(f"git branch failed: {res.stderr.strip()}")
            elif prop.operation_kind == "switch-branch":
                res = run_safe_git(
                    git_executable=git_exe,
                    repo_path=repo_path,
                    subcommand="switch",
                    args=[payload["branch_name"]],
                    sandbox_home=self.sandbox_home,
                    empty_hooks_dir=self.empty_hooks_dir,
                )
                if res.returncode != 0:
                    raise RuntimeError(f"git switch failed: {res.stderr.strip()}")
            elif prop.operation_kind == "commit":
                execute_commit(
                    git_executable=git_exe,
                    repo_path=repo_path,
                    subject=payload["commit_subject"],
                    body=payload.get("commit_body", ""),
                    sandbox_home=self.sandbox_home,
                    empty_hooks_dir=self.empty_hooks_dir,
                )
            elif prop.operation_kind == "revert-commit":
                execute_local_revert(
                    git_executable=git_exe,
                    repo_path=repo_path,
                    commit_id=payload["commit_id"],
                    sandbox_home=self.sandbox_home,
                    empty_hooks_dir=self.empty_hooks_dir,
                )

            post_head, post_branch = get_head_and_branch(
                git_executable=git_exe,
                repo_path=repo_path,
                sandbox_home=self.sandbox_home,
                empty_hooks_dir=self.empty_hooks_dir,
            )
            op.state = "completed"
            op.post_head = post_head
            op.completed_at = utc_now_iso()
            self.repo.update_operation(op)
            self.repo.update_proposal_state(prop.proposal_id, state="applied", expected_revision=prop.revision, updated_at=op.completed_at)
            self.repo.update_repository_state(
                rec.repository_id,
                repository_state="active",
                current_branch=post_branch,
                head_commit=post_head,
                updated_at=op.completed_at,
                last_validated_at=op.completed_at,
            )
            return op
        except Exception as exc:
            op.state = "failed"
            op.failure_code = "git_operation_failed"
            op.recovery_guidance = str(exc)[:300]
            op.completed_at = utc_now_iso()
            self.repo.update_operation(op)
            raise
        finally:
            self.locks.release(prop.repository_id, op_id)
