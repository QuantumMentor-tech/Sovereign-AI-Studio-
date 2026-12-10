"""
Unified External LLM Provider Gateway Service — Step 38.
Coordinates provider registration, session credentials, explicit user confirmation,
model discovery, bounded retries, cancellation, and sanitized usage recording.
"""
from __future__ import annotations
import logging
import threading
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Optional

from sovereign_backend.providers.base import BaseProviderAdapter
from sovereign_backend.providers.cancellation import ProviderCancellationToken
from sovereign_backend.providers.credentials import SessionCredentialStore
from sovereign_backend.providers.models import (
    NormalizedProviderModel,
    ProviderCapabilities,
    ProviderError,
    ProviderGenerateRequest,
    ProviderGenerateResponse,
    ProviderProbeResult,
    ProviderRecord,
    ProviderStreamEvent,
    ProviderUsageRecord,
)
from sovereign_backend.providers.registry import ProviderRegistry, build_default_provider_registry
from sovereign_backend.providers.repository import ProviderRepository
from sovereign_backend.providers.retry import compute_retry_delay

__all__ = ["ProviderGatewayService"]

logger = logging.getLogger(__name__)

_ALLOWED_ROLES = frozenset({"system", "user", "assistant"})
_ALLOWED_CONTENT_TYPES = frozenset({"text"})


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class ProviderGatewayService:
    def __init__(
        self,
        db_path: Path,
        *,
        busy_timeout_ms: int = 5000,
        registry: Optional[ProviderRegistry] = None,
        credential_store: Optional[SessionCredentialStore] = None,
    ) -> None:
        self._db_path = db_path
        self._repo = ProviderRepository(db_path, busy_timeout_ms=busy_timeout_ms)
        self._registry = registry or build_default_provider_registry()
        self._credentials = credential_store or SessionCredentialStore()
        self._active_lock = threading.Lock()
        self._active_cancellations: dict[str, ProviderCancellationToken] = {}
        self.sync_registered_providers()

    @property
    def registry(self) -> ProviderRegistry:
        return self._registry

    @property
    def credentials(self) -> SessionCredentialStore:
        return self._credentials

    def sync_registered_providers(self) -> None:
        for adapter in self._registry.all_adapters():
            self._repo.ensure_provider_row(
                provider_id=adapter.provider_id,
                display_name=adapter.display_name,
                api_surface_version=adapter.api_surface_version,
            )

    def _to_record(self, row: dict, adapter: Optional[BaseProviderAdapter]) -> ProviderRecord:
        caps = adapter.capabilities if adapter is not None else ProviderCapabilities()
        return ProviderRecord(
            provider_id=row["provider_id"],
            display_name=row["display_name"],
            enabled=bool(row["enabled"]),
            availability_state=row["availability_state"],
            credential_configured=self._credentials.has_credential(row["provider_id"]),
            api_surface_version=row["api_surface_version"],
            last_probe_at=row["last_probe_at"],
            last_probe_error_code=row["last_probe_error_code"],
            capabilities=caps,
            revision=row["revision"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def list_providers(self) -> list[ProviderRecord]:
        self.sync_registered_providers()
        rows = self._repo.list_provider_rows()
        return [
            self._to_record(row, self._registry.get(row["provider_id"]))
            for row in rows
        ]

    def get_provider(self, provider_id: str) -> Optional[ProviderRecord]:
        adapter = self._registry.get(provider_id)
        if adapter is None:
            return None
        row = self._repo.ensure_provider_row(
            provider_id=adapter.provider_id,
            display_name=adapter.display_name,
            api_surface_version=adapter.api_surface_version,
        )
        return self._to_record(row, adapter)

    def set_enabled(self, provider_id: str, enabled: bool) -> Optional[ProviderRecord]:
        adapter = self._registry.get(provider_id)
        if adapter is None:
            return None
        self._repo.ensure_provider_row(
            provider_id=adapter.provider_id,
            display_name=adapter.display_name,
            api_surface_version=adapter.api_surface_version,
        )
        row = self._repo.set_enabled(provider_id, enabled)
        return self._to_record(row, adapter) if row else None

    def set_credential(self, provider_id: str, secret: str) -> Optional[ProviderRecord]:
        adapter = self._registry.get(provider_id)
        if adapter is None:
            return None
        self._credentials.set_credential(provider_id, secret)
        self._repo.ensure_provider_row(
            provider_id=adapter.provider_id,
            display_name=adapter.display_name,
            api_surface_version=adapter.api_surface_version,
        )
        row = self._repo.update_probe_state(
            provider_id,
            availability_state="unknown",
            last_probe_error_code=None,
        )
        return self._to_record(row, adapter) if row else None

    def clear_credential(self, provider_id: str) -> Optional[ProviderRecord]:
        adapter = self._registry.get(provider_id)
        if adapter is None:
            return None
        self._credentials.clear_credential(provider_id)
        row = self._repo.update_probe_state(
            provider_id,
            availability_state="not-configured",
            last_probe_error_code=None,
        )
        return self._to_record(row, adapter) if row else None

    def probe_provider(self, provider_id: str) -> ProviderProbeResult:
        adapter = self._registry.get(provider_id)
        if adapter is None:
            raise ProviderError("provider-invalid-request", "Provider is not registered.")
        self._repo.ensure_provider_row(
            provider_id=adapter.provider_id,
            display_name=adapter.display_name,
            api_surface_version=adapter.api_surface_version,
        )
        cred = self._credentials.get_credential(provider_id)
        if not cred:
            res = ProviderProbeResult(
                provider_id=provider_id,
                availability_state="not-configured",
                api_surface_version=adapter.api_surface_version,
                probed_at=_now(),
            )
            self._repo.update_probe_state(
                provider_id,
                availability_state="not-configured",
                last_probe_at=res.probed_at,
                last_probe_error_code=None,
            )
            return res

        res = adapter.probe(cred)
        # Never auto-enable on successful probe
        self._repo.update_probe_state(
            provider_id,
            availability_state=res.availability_state,
            api_surface_version=res.api_surface_version or adapter.api_surface_version,
            last_probe_at=res.probed_at or _now(),
            last_probe_error_code=res.error_category,
        )
        return res

    def list_models(
        self,
        provider_id: str,
        *,
        force_refresh: bool = False,
    ) -> list[NormalizedProviderModel]:
        adapter = self._registry.get(provider_id)
        if adapter is None:
            raise ProviderError("provider-invalid-request", "Provider is not registered.")
        cred = self._credentials.get_credential(provider_id)
        if not cred:
            raise ProviderError(
                "provider-authentication-failed",
                "Provider credential is not configured for this session.",
                retryable=False,
            )
        return adapter.list_models(cred, force_refresh=force_refresh)

    def _validate_request(self, request: ProviderGenerateRequest) -> BaseProviderAdapter:
        if not request.explicit_user_confirmed:
            raise ProviderError(
                "provider-invalid-request",
                "External provider requests require explicit user confirmation.",
                retryable=False,
            )
        adapter = self._registry.get(request.provider_id)
        if adapter is None:
            raise ProviderError("provider-invalid-request", "Provider is not registered.")

        rec = self.get_provider(request.provider_id)
        if rec is None or not rec.enabled:
            raise ProviderError(
                "provider-permission-denied",
                "External provider is disabled in settings.",
                retryable=False,
            )
        if not request.messages:
            raise ProviderError("provider-invalid-request", "At least one message is required.")
        for msg in request.messages:
            if msg.role not in _ALLOWED_ROLES:
                raise ProviderError(
                    "provider-invalid-request",
                    f"Unsupported message role: {msg.role}",
                    retryable=False,
                )
            if msg.content_type not in _ALLOWED_CONTENT_TYPES:
                raise ProviderError(
                    "provider-invalid-request",
                    f"Unsupported content type: {msg.content_type}",
                    retryable=False,
                )
        return adapter

    def generate(self, request: ProviderGenerateRequest) -> ProviderGenerateResponse:
        adapter = self._validate_request(request)
        cred = self._credentials.get_credential(request.provider_id)
        if not cred:
            raise ProviderError(
                "provider-authentication-failed",
                "Provider credential is not configured for this session.",
                retryable=False,
            )

        req_id = request.request_id or str(uuid.uuid4())
        token = ProviderCancellationToken()
        with self._active_lock:
            self._active_cancellations[req_id] = token

        start = time.perf_counter()
        attempt = 0
        try:
            while True:
                if token.is_cancelled():
                    raise ProviderError("provider-stream-interrupted", "Request cancelled.", retryable=False)
                try:
                    resp = adapter.generate(request, cred, token)
                    duration_ms = int((time.perf_counter() - start) * 1000)
                    self._repo.save_usage_record(
                        provider_id=request.provider_id,
                        provider_model_id=request.model_id,
                        request_id=req_id,
                        input_tokens=resp.usage.input_tokens,
                        output_tokens=resp.usage.output_tokens,
                        cached_input_tokens=resp.usage.cached_input_tokens,
                        total_tokens=resp.usage.total_tokens,
                        provider_reported=resp.usage.provider_reported,
                        status=resp.content_safety.outcome if resp.content_safety.outcome != "ok" else "completed",
                        duration_ms=duration_ms,
                    )
                    return resp
                except ProviderError as err:
                    delay = compute_retry_delay(err, attempt, stream_delta_emitted=False)
                    if delay is not None and not token.is_cancelled():
                        attempt += 1
                        time.sleep(delay)
                        continue
                    duration_ms = int((time.perf_counter() - start) * 1000)
                    self._repo.save_usage_record(
                        provider_id=request.provider_id,
                        provider_model_id=request.model_id,
                        request_id=req_id,
                        input_tokens=None,
                        output_tokens=None,
                        cached_input_tokens=None,
                        total_tokens=None,
                        provider_reported=False,
                        status="failed",
                        error_category=err.category,
                        duration_ms=duration_ms,
                    )
                    raise
        finally:
            with self._active_lock:
                self._active_cancellations.pop(req_id, None)

    def generate_stream(
        self,
        request: ProviderGenerateRequest,
        on_event: Callable[[ProviderStreamEvent], None],
    ) -> ProviderGenerateResponse:
        adapter = self._validate_request(request)
        cred = self._credentials.get_credential(request.provider_id)
        if not cred:
            raise ProviderError(
                "provider-authentication-failed",
                "Provider credential is not configured for this session.",
                retryable=False,
            )

        req_id = request.request_id or str(uuid.uuid4())
        token = ProviderCancellationToken()
        with self._active_lock:
            self._active_cancellations[req_id] = token

        start = time.perf_counter()
        attempt = 0
        delta_emitted = False

        def _wrapped_on_event(evt: ProviderStreamEvent) -> None:
            nonlocal delta_emitted
            if evt.event_type == "delta" and evt.text_delta:
                delta_emitted = True
            on_event(evt)

        try:
            while True:
                if token.is_cancelled():
                    raise ProviderError("provider-stream-interrupted", "Request cancelled.", retryable=False)
                try:
                    resp = adapter.generate_stream(request, cred, token, _wrapped_on_event)
                    duration_ms = int((time.perf_counter() - start) * 1000)
                    self._repo.save_usage_record(
                        provider_id=request.provider_id,
                        provider_model_id=request.model_id,
                        request_id=req_id,
                        input_tokens=resp.usage.input_tokens,
                        output_tokens=resp.usage.output_tokens,
                        cached_input_tokens=resp.usage.cached_input_tokens,
                        total_tokens=resp.usage.total_tokens,
                        provider_reported=resp.usage.provider_reported,
                        status="completed",
                        duration_ms=duration_ms,
                    )
                    return resp
                except ProviderError as err:
                    delay = compute_retry_delay(err, attempt, stream_delta_emitted=delta_emitted)
                    if delay is not None and not token.is_cancelled():
                        attempt += 1
                        time.sleep(delay)
                        continue
                    duration_ms = int((time.perf_counter() - start) * 1000)
                    self._repo.save_usage_record(
                        provider_id=request.provider_id,
                        provider_model_id=request.model_id,
                        request_id=req_id,
                        input_tokens=None,
                        output_tokens=None,
                        cached_input_tokens=None,
                        total_tokens=None,
                        provider_reported=False,
                        status="failed",
                        error_category=err.category,
                        duration_ms=duration_ms,
                    )
                    raise
        finally:
            with self._active_lock:
                self._active_cancellations.pop(req_id, None)

    def cancel_request(self, request_id: str) -> bool:
        with self._active_lock:
            token = self._active_cancellations.get(request_id)
        if token is None:
            return False
        token.cancel()
        return True

    def list_usage(
        self,
        *,
        provider_id: Optional[str] = None,
        limit: int = 50,
    ) -> list[ProviderUsageRecord]:
        return self._repo.list_usage_records(provider_id=provider_id, limit=limit)

    def shutdown(self) -> None:
        with self._active_lock:
            for token in self._active_cancellations.values():
                token.cancel()
            self._active_cancellations.clear()
        self._credentials.clear_all()
