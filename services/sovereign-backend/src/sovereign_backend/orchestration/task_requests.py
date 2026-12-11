"""
Task Request Normalizer and Validator (Step 44).
"""
from __future__ import annotations

from datetime import datetime, timezone
import uuid

from sovereign_backend.orchestration.models import (
    MAX_REQUEST_TEXT_LENGTH,
    RequestOrigin,
    RequestedOutputKind,
    TaskRequestRecord,
)

APPROVED_ORIGINS: frozenset[str] = frozenset(
    {
        "session-composer",
        "dashboard-action",
        "workspace-action",
        "future-agent-request",
        "test-fixture",
    }
)

APPROVED_OUTPUT_KINDS: frozenset[str] = frozenset(
    {
        "text-response",
        "structured-data",
        "code",
        "document-draft",
        "research-summary",
        "classification",
        "plan",
        "unknown",
    }
)


def normalize_task_request_input(
    *,
    request_text: str,
    project_id: str | None = None,
    workspace_id: str | None = None,
    session_id: str | None = None,
    request_origin: RequestOrigin = "session-composer",
    requested_output_kind: RequestedOutputKind = "text-response",
    explicit_provider_preference: str | None = None,
    explicit_local_preference: bool = True,
    allow_external_processing: bool = False,
) -> TaskRequestRecord:
    if not isinstance(request_text, str):
        raise ValueError("request_text must be a string.")
    if "\x00" in request_text:
        raise ValueError("request_text must not contain NUL characters.")

    # Strip disallowed control chars except \n, \r, \t
    cleaned = "".join(
        ch for ch in request_text if ch in ("\n", "\r", "\t") or ord(ch) >= 32
    ).strip()
    if not cleaned:
        raise ValueError("request_text must not be empty.")
    if len(cleaned) > MAX_REQUEST_TEXT_LENGTH:
        raise ValueError(
            f"request_text exceeds maximum length of {MAX_REQUEST_TEXT_LENGTH} characters."
        )

    if request_origin not in APPROVED_ORIGINS:
        raise ValueError(f"Unsupported request_origin: {request_origin}")
    if requested_output_kind not in APPROVED_OUTPUT_KINDS:
        raise ValueError(f"Unsupported requested_output_kind: {requested_output_kind}")

    # Persistent non-fixture requests require project_id
    if request_origin != "test-fixture" and not (project_id and project_id.strip()):
        raise ValueError("project_id is required for persistent task requests.")

    now = datetime.now(timezone.utc).isoformat()
    pref_provider = (
        explicit_provider_preference.strip()
        if explicit_provider_preference and explicit_provider_preference.strip()
        else None
    )

    return TaskRequestRecord(
        task_request_id=f"treq-{uuid.uuid4().hex}",
        project_id=project_id.strip() if project_id and project_id.strip() else None,
        workspace_id=workspace_id.strip() if workspace_id and workspace_id.strip() else None,
        session_id=session_id.strip() if session_id and session_id.strip() else None,
        request_origin=request_origin,
        request_text=cleaned,
        requested_output_kind=requested_output_kind,
        explicit_provider_preference=pref_provider,
        explicit_local_preference=bool(explicit_local_preference),
        allow_external_processing=bool(allow_external_processing),
        status="active",
        revision=1,
        created_at=now,
        updated_at=now,
    )
