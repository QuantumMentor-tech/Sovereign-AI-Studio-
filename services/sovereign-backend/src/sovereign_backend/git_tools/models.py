"""
Domain models, limits, and states for Step 54: Git and Repository Management Tools.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

REPOSITORY_STATES: frozenset[str] = frozenset({
    "active",
    "missing",
    "invalid",
    "unsupported",
    "conflicted",
    "locked",
    "revoked",
})

GIT_PROPOSAL_STATES: frozenset[str] = frozenset({
    "draft",
    "validated",
    "awaiting-approval",
    "approved",
    "applied",
    "rejected",
    "expired",
    "superseded",
    "conflicted",
    "invalid",
})

MAX_DIFF_FILES = 100
MAX_TOTAL_DIFF_BYTES = 2 * 1024 * 1024  # 2 MiB
MAX_SINGLE_FILE_DIFF_BYTES = 512 * 1024  # 512 KiB
MAX_DIFF_LINES = 20_000
DEFAULT_COMMIT_LIMIT = 50
MAX_COMMIT_LIMIT = 500
MAX_STAGE_PATHS = 100
MAX_BRANCH_NAME_CHARS = 200
MAX_COMMIT_SUBJECT_CHARS = 120
MAX_COMMIT_BODY_CHARS = 10_000
PROPOSAL_EXPIRATION_MINUTES = 10
GIT_POLICY_VERSION = "1.0.0"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class GitRepositoryRecord:
    repository_id: str
    workspace_root_id: str
    project_id: str
    workspace_id: str | None
    safe_name: str
    relative_repository_root: str
    repository_state: str
    current_branch: str | None
    head_commit: str | None
    git_version: str | None
    policy_version: str
    revision: int
    created_at: str
    updated_at: str
    last_validated_at: str | None = None

    def to_sanitized_dict(self) -> dict[str, Any]:
        return {
            "repository_id": self.repository_id,
            "workspace_root_id": self.workspace_root_id,
            "project_id": self.project_id,
            "workspace_id": self.workspace_id,
            "safe_name": self.safe_name,
            "relative_repository_root": self.relative_repository_root,
            "repository_state": self.repository_state,
            "current_branch": self.current_branch,
            "head_commit": self.head_commit,
            "git_version": self.git_version,
            "policy_version": self.policy_version,
            "revision": self.revision,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "last_validated_at": self.last_validated_at,
        }


@dataclass
class GitProposalRecord:
    proposal_id: str
    repository_id: str
    operation_kind: str
    state: str
    safe_summary: str
    expected_head: str | None
    expected_branch: str | None
    expected_repo_revision: int
    payload_json: str
    preview_json: str
    risk_level: str
    required_permissions_json: str
    expires_at: str
    revision: int
    created_at: str
    updated_at: str


@dataclass
class GitOperationRecord:
    operation_id: str
    proposal_id: str
    repository_id: str
    operation_kind: str
    state: str
    authorization_grant_id: str
    pre_head: str | None
    post_head: str | None
    failure_code: str | None
    recovery_guidance: str | None
    started_at: str
    completed_at: str | None
    created_at: str
