"""
Domain models, vocabularies, and bounds for Step 51: Unified Tool Protocol and Tool Registry.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

TOOL_CATEGORIES: frozenset[str] = frozenset({
    "system",
    "workspace",
    "filesystem",
    "terminal",
    "git",
    "browser",
    "research",
    "document",
    "spreadsheet",
    "email",
    "data",
    "integration",
})

TOOL_STATES: frozenset[str] = frozenset({
    "available",
    "unavailable",
    "disabled",
    "invalid",
    "deprecated",
    "future",
})

TOOL_CAPABILITIES: frozenset[str] = frozenset({
    "registry-inspection",
    "workspace-list",
    "workspace-stat",
    "workspace-read",
    "workspace-search",
    "workspace-write",
    "workspace-move",
    "workspace-copy",
    "workspace-trash",
    "terminal-execute",
    "git-read",
    "git-write",
    "browser-read",
    "network-research",
    "document-read",
    "document-write",
    "spreadsheet-read",
    "spreadsheet-write",
    "email-read",
    "email-draft",
    "email-send",
    "data-transform",
    "integration-call",
})

ACTIVE_CAPABILITIES_STEP51: frozenset[str] = frozenset({"registry-inspection"})

TOOL_PERMISSIONS: frozenset[str] = frozenset({
    "tool.registry.read",
    "tool.invoke",
    "workspace.root.read",
    "workspace.file.list",
    "workspace.file.stat",
    "workspace.file.read",
    "workspace.file.search",
    "workspace.file.write",
    "workspace.file.move",
    "workspace.file.copy",
    "workspace.file.trash",
    "terminal.execute",
    "git.read",
    "git.write",
    "browser.read",
    "network.research",
    "document.read",
    "document.write",
    "spreadsheet.read",
    "spreadsheet.write",
    "email.read",
    "email.draft",
    "email.send",
    "integration.call",
})

ACTIVE_PERMISSIONS_STEP51: frozenset[str] = frozenset({
    "tool.registry.read",
    "tool.invoke",
})

RISK_LEVELS: frozenset[str] = frozenset({"low", "moderate", "high", "critical"})

SIDE_EFFECT_CLASSES: frozenset[str] = frozenset({
    "none",
    "read-only",
    "reversible-write",
    "irreversible-write",
    "external-side-effect",
    "system-side-effect",
})

SANDBOX_PROFILES: frozenset[str] = frozenset({
    "none-required",
    "backend-process",
    "workspace-read",
    "workspace-write",
    "terminal-sandbox",
    "browser-sandbox",
    "integration-sandbox",
    "unavailable",
})

IDEMPOTENCY_MODES: frozenset[str] = frozenset({
    "idempotent",
    "conditionally-idempotent",
    "non-idempotent",
    "unknown",
})

ROLLBACK_SUPPORT_MODES: frozenset[str] = frozenset({
    "not-required",
    "supported",
    "partial",
    "unsupported",
    "unknown",
})

CANCELLATION_POLICIES: frozenset[str] = frozenset({
    "not-needed",
    "cooperative",
    "forced-owned-resource",
    "unsupported",
})

EXECUTOR_KINDS: frozenset[str] = frozenset({
    "built-in-python",
    "future-sandboxed-process",
    "future-mcp",
    "future-plugin",
})

TOOL_INVOCATION_STATES: frozenset[str] = frozenset({
    "created",
    "validating",
    "authorized",
    "queued",
    "running",
    "cancelling",
    "cancelled",
    "succeeded",
    "failed",
    "timed-out",
    "rejected",
})

PROGRESS_KINDS: frozenset[str] = frozenset({
    "indeterminate",
    "percentage",
    "items",
    "bytes",
})

GLOBAL_MAX_TIMEOUT_SECONDS = 600
MAX_MANIFEST_FILE_BYTES = 128 * 1024
MAX_TOOL_OUTPUT_BYTES = 256 * 1024
PRODUCTION_TOOL_IDS_STEP51: frozenset[str] = frozenset({"system.tool-registry-status"})


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class ToolDefinitionRecord:
    tool_id: str
    display_name: str
    description: str
    category: str
    current_version: str
    status: str
    risk_level: str
    side_effect_class: str
    created_by: str
    created_at: str
    updated_at: str


@dataclass
class ToolVersionRecord:
    tool_version_id: str
    tool_id: str
    version: str
    protocol_version: str
    manifest_json: str
    manifest_checksum: str
    status: str
    created_at: str
    superseded_at: str | None = None


@dataclass
class ToolEnableStateRecord:
    tool_id: str
    enabled: bool
    revision: int
    updated_by: str
    updated_at: str


@dataclass
class ToolValidationRecord:
    validation_id: str
    tool_id: str
    version: str
    valid: bool
    checksum_matched: bool
    errors_json: str
    validated_at: str


@dataclass
class ToolCompatibilityRecord:
    compatibility_id: str
    tool_id: str
    version: str
    status: str  # compatible | compatible-with-warning | incompatible | unknown
    reasons_json: str
    evaluated_at: str


@dataclass
class ToolInvocationRecord:
    invocation_id: str
    tool_id: str
    tool_version: str
    execution_run_id: str | None
    execution_run_step_id: str | None
    authorization_grant_id: str | None
    state: str
    input_digest: str | None
    output_size_bytes: int | None
    started_at: str | None
    completed_at: str | None
    failure_code: str | None
    trace_id: str | None
    span_id: str | None
    created_at: str


@dataclass
class ToolInvocationEventRecord:
    event_id: str
    invocation_id: str
    tool_id: str
    sequence: int
    stage: str
    progress_kind: str
    progress_value: float | None
    safe_message: str
    occurred_at: str
