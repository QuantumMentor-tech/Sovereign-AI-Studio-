"""
Service layer for OpenAI-compatible external providers — Step 42.
"""
from __future__ import annotations
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Optional

from sovereign_backend.providers.cancellation import ProviderCancellationToken
from sovereign_backend.providers.compatible.adapter import CompatibleProviderAdapter
from sovereign_backend.providers.compatible.models import CompatibleProviderRecord
from sovereign_backend.providers.compatible.repository import CompatibleProviderRepository
from sovereign_backend.providers.compatible.transport import CompatibleTransport
from sovereign_backend.providers.compatible.url_policy import validate_compatible_base_url
from sovereign_backend.providers.credentials import SessionCredentialStore
from sovereign_backend.providers.models import (
    NormalizedProviderModel,
    ProviderError,
    ProviderGenerateRequest,
    ProviderGenerateResponse,
    ProviderStreamEvent,
)

__all__ = ["CompatibleProviderService"]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class CompatibleProviderService:
    def __init__(
        self,
        db_path: Path,
        *,
        busy_timeout_ms: int = 5000,
        credential_store: Optional[SessionCredentialStore] = None,
        transport: Optional[CompatibleTransport] = None,
        allow_test_loopback: bool = False,
    ) -> None:
        self._repo = CompatibleProviderRepository(db_path, busy_timeout_ms=busy_timeout_ms)
        self._credentials = credential_store or SessionCredentialStore()
        self._transport = transport or CompatibleTransport()
        self._adapter = CompatibleProviderAdapter(transport=self._transport)
        self._allow_test_loopback = allow_test_loopback

    @property
    def credentials(self) -> SessionCredentialStore:
        return self._credentials

    def list_providers(self, *, include_archived: bool = False) -> list[CompatibleProviderRecord]:
        return self._repo.list_endpoints(
            include_archived=include_archived,
            has_cred_fn=self._credentials.has_credential,
        )

    def get_provider(self, compatible_provider_id: str) -> Optional[CompatibleProviderRecord]:
        return self._repo.get_endpoint(
            compatible_provider_id,
            credential_configured=self._credentials.has_credential(compatible_provider_id),
        )

    def create_provider(self, *, display_name: str, base_url: str) -> CompatibleProviderRecord:
        name = display_name.strip()
        if not name or len(name) > 120:
            raise ProviderError("provider-invalid-request", "Display name must be 1 to 120 characters.", retryable=False)
        norm_url, _ = validate_compatible_base_url(
            base_url,
            allow_test_loopback=self._allow_test_loopback,
        )
        return self._repo.create_endpoint(display_name=name, base_url=norm_url)

    def update_provider(
        self,
        compatible_provider_id: str,
        *,
        display_name: Optional[str] = None,
        base_url: Optional[str] = None,
        enabled: Optional[bool] = None,
        expected_revision: Optional[int] = None,
    ) -> Optional[CompatibleProviderRecord]:
        norm_url: Optional[str] = None
        if base_url is not None:
            norm_url, _ = validate_compatible_base_url(
                base_url,
                allow_test_loopback=self._allow_test_loopback,
            )
        updated = self._repo.update_endpoint(
            compatible_provider_id,
            display_name=display_name.strip() if display_name is not None else None,
            base_url=norm_url,
            enabled=enabled,
            expected_revision=expected_revision,
        )
        if updated is None:
            return None
        return self.get_provider(compatible_provider_id)

    def archive_provider(self, compatible_provider_id: str) -> Optional[CompatibleProviderRecord]:
        rec = self._repo.archive_endpoint(compatible_provider_id)
        return self.get_provider(compatible_provider_id) if rec else None

    def restore_provider(self, compatible_provider_id: str) -> Optional[CompatibleProviderRecord]:
        rec = self._repo.restore_endpoint(compatible_provider_id)
        return self.get_provider(compatible_provider_id) if rec else None

    def set_credential(self, compatible_provider_id: str, secret: Optional[str]) -> Optional[CompatibleProviderRecord]:
        rec = self._repo.get_endpoint(compatible_provider_id)
        if rec is None:
            return None
        if secret is None or secret.strip() == "":
            self._credentials.clear_credential(compatible_provider_id)
            self._repo.update_probe_state(compatible_provider_id, availability_state="not-configured", last_probe_error_code=None)
        else:
            self._credentials.set_credential(compatible_provider_id, secret)
            self._repo.update_probe_state(compatible_provider_id, availability_state="unknown", last_probe_error_code=None)
        return self.get_provider(compatible_provider_id)

    def test_connection(self, compatible_provider_id: str) -> CompatibleProviderRecord:
        rec = self.get_provider(compatible_provider_id)
        if rec is None:
            raise ProviderError("provider-invalid-request", "Compatible provider not found.", retryable=False)
        cred = self._credentials.get_credential(compatible_provider_id)
        if not cred:
            self._repo.update_probe_state(compatible_provider_id, availability_state="not-configured", last_probe_at=_now())
            return self.get_provider(compatible_provider_id)  # type: ignore[return-value]
        try:
            self._adapter.list_models(compatible_provider_id, rec.base_url, cred)
            self._repo.update_probe_state(
                compatible_provider_id,
                availability_state="available",
                last_probe_at=_now(),
                last_probe_error_code=None,
            )
        except ProviderError as err:
            self._repo.update_probe_state(
                compatible_provider_id,
                availability_state="unavailable",
                last_probe_at=_now(),
                last_probe_error_code=err.category,
            )
            raise
        return self.get_provider(compatible_provider_id)  # type: ignore[return-value]

    def refresh_models(self, compatible_provider_id: str) -> list[NormalizedProviderModel]:
        rec = self.get_provider(compatible_provider_id)
        if rec is None:
            raise ProviderError("provider-invalid-request", "Compatible provider not found.", retryable=False)
        if rec.status == "archived":
            raise ProviderError("provider-permission-denied", "Cannot refresh archived compatible provider.", retryable=False)
        cred = self._credentials.get_credential(compatible_provider_id)
        if not cred:
            raise ProviderError("provider-authentication-failed", "Compatible provider credential not configured.", retryable=False)
        models = self._adapter.list_models(compatible_provider_id, rec.base_url, cred)
        self._repo.sync_discovered_models(compatible_provider_id, [m.provider_model_id for m in models])
        return models

    def set_model_allowlist(self, compatible_provider_id: str, enabled_model_ids: list[str]) -> Optional[CompatibleProviderRecord]:
        rec = self._repo.get_endpoint(compatible_provider_id)
        if rec is None:
            return None
        for mid in enabled_model_ids:
            if not mid or len(mid) > 256 or any(ord(c) < 32 for c in mid):
                raise ProviderError("provider-invalid-request", "Invalid model ID in allowlist.", retryable=False)
        self._repo.set_model_allowlist(compatible_provider_id, enabled_model_ids)
        return self.get_provider(compatible_provider_id)

    def _validate_for_generate(self, compatible_provider_id: str, request: ProviderGenerateRequest) -> tuple[CompatibleProviderRecord, str]:
        if not request.explicit_user_confirmed:
            raise ProviderError("provider-invalid-request", "Explicit user confirmation is required.", retryable=False)
        rec = self.get_provider(compatible_provider_id)
        if rec is None:
            raise ProviderError("provider-invalid-request", "Compatible provider not found.", retryable=False)
        if rec.status == "archived" or not rec.enabled:
            raise ProviderError("provider-permission-denied", "Compatible provider is disabled or archived.", retryable=False)
        allowed_models = {a.model_id for a in rec.allowlist if a.enabled and a.status == "active"}
        if not allowed_models or request.model_id not in allowed_models:
            raise ProviderError("provider-model-not-found", "Model is not enabled in the compatible provider allowlist.", retryable=False)
        cred = self._credentials.get_credential(compatible_provider_id)
        if not cred:
            raise ProviderError("provider-authentication-failed", "Compatible provider credential not configured.", retryable=False)
        return rec, cred

    def generate(
        self,
        compatible_provider_id: str,
        request: ProviderGenerateRequest,
        cancellation: Optional[ProviderCancellationToken] = None,
    ) -> ProviderGenerateResponse:
        rec, cred = self._validate_for_generate(compatible_provider_id, request)
        tok = cancellation or ProviderCancellationToken()
        return self._adapter.generate(rec.base_url, request, cred, tok)

    def generate_stream(
        self,
        compatible_provider_id: str,
        request: ProviderGenerateRequest,
        on_event: Callable[[ProviderStreamEvent], None],
        cancellation: Optional[ProviderCancellationToken] = None,
    ) -> ProviderGenerateResponse:
        rec, cred = self._validate_for_generate(compatible_provider_id, request)
        tok = cancellation or ProviderCancellationToken()
        return self._adapter.generate_stream(rec.base_url, request, cred, tok, on_event)
