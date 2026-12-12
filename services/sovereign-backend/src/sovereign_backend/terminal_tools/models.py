"""
Domain models, limits, and states for Step 53: Sandboxed Terminal Execution.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

SECURITY_LEVELS: frozenset[str] = frozenset({
    "verified-isolated",
    "restricted-host-process",
    "unavailable",
})

BACKEND_TYPES: frozenset[str] = frozenset({
    "container",
    "linux-bubblewrap",
    "windows-restricted-process",
    "macos-restricted-process",
    "test-fake",
})

BACKEND_STATES: frozenset[str] = frozenset({
    "available",
    "degraded",
    "unavailable",
    "invalid",
    "disabled",
})

SANDBOX_MODES: frozenset[str] = frozenset({"read-only", "ephemeral-write"})
NETWORK_POLICIES: frozenset[str] = frozenset({"disabled", "approved-fixed-destinations", "unavailable-to-control"})

PROPOSAL_STATES: frozenset[str] = frozenset({
    "draft",
    "validated",
    "awaiting-approval",
    "approved",
    "executing",
    "completed",
    "failed",
    "cancelled",
    "expired",
    "superseded",
    "invalid",
})

MAX_SNAPSHOT_ENTRIES = 20_000
MAX_SNAPSHOT_TOTAL_BYTES = 500 * 1024 * 1024  # 500 MiB
MAX_SNAPSHOT_FILE_BYTES = 20 * 1024 * 1024  # 20 MiB
MAX_SNAPSHOT_DEPTH = 30

MAX_OUTPUT_CHUNK_BYTES = 16 * 1024  # 16 KiB
MAX_COMBINED_OUTPUT_BYTES = 10 * 1024 * 1024  # 10 MiB
MAX_RETAINED_STDOUT_BYTES = 1 * 1024 * 1024  # 1 MiB
MAX_RETAINED_STDERR_BYTES = 512 * 1024  # 512 KiB
PROPOSAL_EXPIRATION_MINUTES = 10


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class SandboxBackendRecord:
    backend_id: str
    backend_type: str
    security_level: str
    version: str
    platform: str
    filesystem_isolation: bool
    network_isolation: bool
    process_isolation: bool
    resource_limits: bool
    workspace_snapshot_support: bool
    change_detection_support: bool
    availability_state: str
    safe_warnings_json: str
    last_probe_at: str


@dataclass
class CommandProposalRecord:
    command_proposal_id: str
    workspace_root_id: str
    command_profile_id: str
    command_profile_version: str
    safe_executable_name: str
    logical_arguments_json: str
    display_command: str
    sandbox_backend_id: str
    sandbox_security_level: str
    sandbox_mode: str
    network_policy: str
    resource_limits_json: str
    working_directory_relative: str
    risk_level: str
    state: str
    expires_at: str
    revision: int
    created_at: str
    updated_at: str


@dataclass
class TerminalExecutionRecord:
    execution_id: str
    command_proposal_id: str
    workspace_root_id: str
    command_profile_id: str
    sandbox_backend_id: str
    sandbox_security_level: str
    sandbox_mode: str
    authorization_grant_id: str
    state: str
    exit_code: int | None
    failure_code: str | None
    stdout_text: str
    stderr_text: str
    stdout_bytes: int
    stderr_bytes: int
    truncated: bool
    cleanup_status: str
    duration_ms: int
    started_at: str | None
    completed_at: str | None
    created_at: str


@dataclass
class SandboxChangeSetRecord:
    change_set_id: str
    execution_id: str
    workspace_root_id: str
    changes_json: str
    imported_proposal_id: str | None
    created_at: str


@dataclass
class SandboxCleanupRecord:
    cleanup_id: str
    execution_id: str
    status: str
    detail: str
    cleaned_at: str
