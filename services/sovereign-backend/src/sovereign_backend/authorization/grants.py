"""
Single-use Authorization Grant builder & consumption helper (Step 48).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import uuid

from sovereign_backend.authorization.models import (
    AuthorizationGrantRecord,
    AuthorizationSubject,
    ResourceScope,
)


def build_single_use_grant(
    *,
    approval_request_ids: list[str],
    subject: AuthorizationSubject,
    permissions: list[str],
    resource_scopes: list[ResourceScope],
    conditions: dict[str, object],
    policy_version_id: str,
    ttl_seconds: int,
) -> AuthorizationGrantRecord:
    now = datetime.now(timezone.utc)
    expires = now + timedelta(seconds=max(60, ttl_seconds))
    return AuthorizationGrantRecord(
        authorization_grant_id=f"agrant-{uuid.uuid4().hex}",
        approval_request_ids=list(approval_request_ids),
        subject=subject,
        permissions=list(permissions),
        resource_scopes=list(resource_scopes),
        conditions=dict(conditions),
        policy_version_id=policy_version_id,
        status="active",
        single_use=True,
        issued_at=now.isoformat(),
        expires_at=expires.isoformat(),
        consumed_at=None,
        revision=1,
    )
