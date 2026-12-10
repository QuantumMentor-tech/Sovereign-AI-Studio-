"""
Emergency Stop & global external gateway state controller (Step 43).
- Global kill switch (`external_providers_enabled`, default False)
- Emergency stop (`emergency_stopped`) disables external providers, clears in-memory credential leases,
  and cancels active in-flight provider requests if registered.
"""
from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from typing import Callable

from sovereign_backend.database.connection import open_connection
from sovereign_backend.provider_security.audit import ProviderAuditService
from sovereign_backend.provider_security.credential_broker import CredentialBroker
from sovereign_backend.provider_security.models import (
    DEFAULT_MAX_CONCURRENT_GLOBAL,
    DEFAULT_MAX_CONCURRENT_PER_PROVIDER,
    DEFAULT_MAX_QUEUED_REQUESTS,
    ExternalGatewayState,
    PrivacyPolicyState,
)

_DEFAULT_STATE_ID = "default"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class ExternalGatewayStateController:
    def __init__(
        self,
        db_path: Path | str,
        *,
        busy_timeout_ms: int = 5000,
        broker: CredentialBroker | None = None,
        audit: ProviderAuditService | None = None,
        cancel_inflight_callback: Callable[[], int] | None = None,
    ) -> None:
        self._db_path = Path(db_path)
        self._busy_timeout_ms = busy_timeout_ms
        self._broker = broker
        self._audit = audit
        self._cancel_inflight_callback = cancel_inflight_callback

    def _connect(self):
        return open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms)

    def get_state(self) -> ExternalGatewayState:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_external_gateway_state WHERE state_id = ?",
                (_DEFAULT_STATE_ID,),
            ).fetchone()
            if row is None:
                now = _utc_now_iso()
                conn.execute(
                    """
                    INSERT INTO sovereign_external_gateway_state (
                        state_id, external_providers_enabled, privacy_policy_state,
                        emergency_stopped, max_concurrent_global, max_concurrent_per_provider,
                        max_queued_requests, revision, updated_at
                    ) VALUES (?, 0, 'ask-before-external', 0, ?, ?, ?, 1, ?)
                    """,
                    (
                        _DEFAULT_STATE_ID,
                        DEFAULT_MAX_CONCURRENT_GLOBAL,
                        DEFAULT_MAX_CONCURRENT_PER_PROVIDER,
                        DEFAULT_MAX_QUEUED_REQUESTS,
                        now,
                    ),
                )
                conn.commit()
                row = conn.execute(
                    "SELECT * FROM sovereign_external_gateway_state WHERE state_id = ?",
                    (_DEFAULT_STATE_ID,),
                ).fetchone()
        assert row is not None
        return ExternalGatewayState(
            state_id=str(row["state_id"]),
            external_providers_enabled=bool(row["external_providers_enabled"]),
            privacy_policy_state=str(row["privacy_policy_state"]),  # type: ignore[arg-type]
            emergency_stopped=bool(row["emergency_stopped"]),
            max_concurrent_global=int(row["max_concurrent_global"]),
            max_concurrent_per_provider=int(row["max_concurrent_per_provider"]),
            max_queued_requests=int(row["max_queued_requests"]),
            revision=int(row["revision"]),
            updated_at=str(row["updated_at"]),
        )

    def update_state(
        self,
        *,
        external_providers_enabled: bool | None = None,
        privacy_policy_state: PrivacyPolicyState | None = None,
        max_concurrent_global: int | None = None,
        max_concurrent_per_provider: int | None = None,
        max_queued_requests: int | None = None,
    ) -> ExternalGatewayState:
        current = self.get_state()
        now = _utc_now_iso()
        new_enabled = current.external_providers_enabled if external_providers_enabled is None else external_providers_enabled
        new_policy = current.privacy_policy_state if privacy_policy_state is None else privacy_policy_state
        new_global = current.max_concurrent_global if max_concurrent_global is None else max(1, min(max_concurrent_global, 16))
        new_per_prov = current.max_concurrent_per_provider if max_concurrent_per_provider is None else max(1, min(max_concurrent_per_provider, 8))
        new_queued = current.max_queued_requests if max_queued_requests is None else max(0, min(max_queued_requests, 100))

        # Enabling external providers clears emergency_stopped only if explicitly re-enabled
        new_emergency = current.emergency_stopped and not bool(external_providers_enabled)

        with self._connect() as conn:
            conn.execute(
                """
                UPDATE sovereign_external_gateway_state
                SET external_providers_enabled = ?,
                    privacy_policy_state = ?,
                    emergency_stopped = ?,
                    max_concurrent_global = ?,
                    max_concurrent_per_provider = ?,
                    max_queued_requests = ?,
                    revision = revision + 1,
                    updated_at = ?
                WHERE state_id = ?
                """,
                (
                    1 if new_enabled else 0,
                    new_policy,
                    1 if new_emergency else 0,
                    new_global,
                    new_per_prov,
                    new_queued,
                    now,
                    _DEFAULT_STATE_ID,
                ),
            )
            conn.commit()
        if self._audit is not None and external_providers_enabled is not None:
            self._audit.log_event(
                event_type="provider_enabled" if new_enabled else "provider_disabled",
                detail_code="global_gateway_toggle",
            )
        return self.get_state()

    def trigger_emergency_stop(self) -> dict[str, object]:
        now = _utc_now_iso()
        with self._connect() as conn:
            self.get_state()
            conn.execute(
                """
                UPDATE sovereign_external_gateway_state
                SET external_providers_enabled = 0,
                    emergency_stopped = 1,
                    revision = revision + 1,
                    updated_at = ?
                WHERE state_id = ?
                """,
                (now, _DEFAULT_STATE_ID),
            )
            conn.commit()
        cleared_leases = self._broker.clear_all_in_memory() if self._broker is not None else 0
        cancelled_requests = self._cancel_inflight_callback() if self._cancel_inflight_callback is not None else 0
        if self._audit is not None:
            self._audit.log_event(
                event_type="emergency_stop_triggered",
                detail_code=f"cleared_leases={cleared_leases}",
            )
        return {
            "state": self.get_state(),
            "cleared_leases": cleared_leases,
            "cancelled_requests": cancelled_requests,
        }
