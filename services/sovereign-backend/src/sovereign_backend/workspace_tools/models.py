"""
Domain models, limits, and states for Step 52: Safe File and Workspace Tools.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

ROOT_STATES: frozenset[str] = frozenset({"active", "missing", "unavailable", "invalid", "revoked"})

PROPOSAL_STATES: frozenset[str] = frozenset({
    "draft",
    "validated",
    "awaiting-approval",
    "approved",
    "applied",
    "rejected",
    "expired",
    "superseded",
    "invalid",
    "conflicted",
})

MAX_RELATIVE_PATH_CHARS = 1024
MAX_TEXT_READ_BYTES = 2 * 1024 * 1024  # 2 MiB
MAX_TEXT_READ_OUTPUT_BYTES = 512 * 1024  # 512 KiB
MAX_TEXT_READ_LINES = 2000
MAX_TEXT_WRITE_BYTES = 2 * 1024 * 1024  # 2 MiB
MAX_PATCH_BYTES = 512 * 1024  # 512 KiB
MAX_PATCH_FILES = 20
MAX_LISTING_ENTRIES = 2000
MAX_LISTING_DEPTH = 5
MAX_SEARCH_FILES = 5000
MAX_SEARCH_TOTAL_BYTES = 100 * 1024 * 1024  # 100 MiB
MAX_SEARCH_RESULTS = 1000
MAX_SEARCH_QUERY_CHARS = 500
MAX_SEARCH_EXTENSIONS = 20
MAX_TREE_DEPTH = 20
MAX_COPY_ITEM_BYTES = 10 * 1024 * 1024  # 10 MiB
MAX_RECURSIVE_ENTRIES = 2000
MAX_SNAPSHOT_ITEM_BYTES = 2 * 1024 * 1024  # 2 MiB
MAX_SNAPSHOTS_PER_WORKSPACE = 100
MAX_SNAPSHOT_TOTAL_BYTES = 100 * 1024 * 1024  # 100 MiB
PROPOSAL_EXPIRATION_MINUTES = 15
WORKSPACE_POLICY_VERSION = "1.0.0"


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class WorkspaceRootRecord:
    workspace_root_id: str
    project_id: str
    workspace_id: str | None
    safe_name: str
    private_canonical_path: str
    platform: str
    availability_state: str
    policy_version: str
    revision: int
    created_at: str
    updated_at: str
    last_validated_at: str | None = None

    def to_sanitized_dict(self) -> dict[str, Any]:
        """Never expose private_canonical_path to renderer or external callers."""
        return {
            "workspace_root_id": self.workspace_root_id,
            "project_id": self.project_id,
            "workspace_id": self.workspace_id,
            "safe_name": self.safe_name,
            "platform": self.platform,
            "availability_state": self.availability_state,
            "policy_version": self.policy_version,
            "revision": self.revision,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "last_validated_at": self.last_validated_at,
        }


@dataclass
class ChangeProposalItemRecord:
    item_id: str
    change_proposal_id: str
    relative_path: str
    destination_relative_path: str | None
    item_action: str
    old_digest: str | None
    new_digest: str | None
    unified_diff: str | None
    new_content_text: str | None
    changed_line_count: int = 0


@dataclass
class ChangeProposalRecord:
    change_proposal_id: str
    workspace_root_id: str
    operation_kind: str
    state: str
    safe_summary: str
    risk_level: str
    required_permissions_json: str
    expected_revisions_json: str
    preview_json: str
    expires_at: str
    revision: int
    created_at: str
    updated_at: str
    items: list[ChangeProposalItemRecord] = field(default_factory=list)


@dataclass
class ChangeOperationRecord:
    change_operation_id: str
    change_proposal_id: str
    workspace_root_id: str
    operation_kind: str
    relative_path: str
    state: str
    authorization_grant_id: str
    snapshot_id: str | None
    pre_digest: str | None
    post_digest: str | None
    started_at: str
    completed_at: str | None
    failure_code: str | None
    trace_id: str | None
    span_id: str | None
    created_at: str


@dataclass
class ChangeSnapshotRecord:
    snapshot_id: str
    workspace_root_id: str
    operation_kind: str
    original_relative_path: str
    destination_relative_path: str | None
    prior_existed: bool
    prior_bytes_b64: str | None
    prior_digest: str | None
    post_digest: str | None
    byte_size: int
    created_at: str


@dataclass
class QuarantineItemRecord:
    quarantine_id: str
    workspace_root_id: str
    original_relative_path: str
    item_kind: str
    quarantine_storage_name: str
    content_sha256: str
    byte_size: int
    state: str
    quarantined_at: str
    restored_at: str | None = None


@dataclass
class RollbackOperationRecord:
    rollback_operation_id: str
    change_operation_id: str
    workspace_root_id: str
    snapshot_id: str
    authorization_grant_id: str
    state: str
    failure_code: str | None
    created_at: str
    completed_at: str | None
