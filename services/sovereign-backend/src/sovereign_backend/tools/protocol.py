"""
Unified Tool Protocol envelopes and identifier validation for Step 51.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

from sovereign_backend.tools.models import utc_now_iso

_TOOL_ID_RE = re.compile(r"^[a-z][a-z0-9-]*(\.[a-z0-9][a-z0-9-]*)+$")


class ToolIdentifierError(ValueError):
    """Raised when a tool_id violates namespace naming rules."""


def validate_tool_id(tool_id: str) -> str:
    if not isinstance(tool_id, str) or len(tool_id) < 3 or len(tool_id) > 120:
        raise ToolIdentifierError("tool_id must be 3 to 120 characters.")
    if any(ch in tool_id for ch in ("/", "\\", " ", ":", "?", "#")):
        raise ToolIdentifierError(f"tool_id '{tool_id}' contains forbidden characters.")
    if not _TOOL_ID_RE.match(tool_id):
        raise ToolIdentifierError(
            f"tool_id '{tool_id}' must be lowercase ASCII dot-separated namespace."
        )
    return tool_id


@dataclass(frozen=True)
class ToolInvocationEnvelope:
    invocation_id: str
    tool_protocol_version: str
    tool_id: str
    tool_version: str
    execution_run_id: str
    execution_run_step_id: str
    agent_id: str
    agent_version: str
    skill_id: str
    skill_version: str
    authorization_grant_id: str
    input: dict[str, Any] = field(default_factory=dict)
    requested_timeout_seconds: int = 5
    created_at: str = field(default_factory=utc_now_iso)


@dataclass(frozen=True)
class ToolResultEnvelope:
    invocation_id: str
    tool_id: str
    tool_version: str
    state: str
    output: dict[str, Any]
    output_size_bytes: int
    started_at: str
    completed_at: str
    duration_ms: int
    warnings: list[str] = field(default_factory=list)
    audit_reference: str | None = None
    trace_id: str | None = None
    span_id: str | None = None


@dataclass(frozen=True)
class ToolErrorEnvelope:
    error_code: str
    safe_message: str
    retryable: bool
    tool_id: str
    invocation_id: str
    details: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ToolProgressEvent:
    invocation_id: str
    tool_id: str
    sequence: int
    stage: str
    progress_kind: str
    progress_value: float | None
    safe_message: str
    occurred_at: str = field(default_factory=utc_now_iso)
