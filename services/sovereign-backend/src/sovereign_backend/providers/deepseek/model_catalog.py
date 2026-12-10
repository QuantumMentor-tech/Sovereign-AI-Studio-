"""
DeepSeek dynamic model catalog with 15-minute cache and stale fallback — Step 42.
"""
from __future__ import annotations
import time
from datetime import datetime, timezone
from typing import Any

from sovereign_backend.providers.models import NormalizedProviderModel, ProviderError

__all__ = ["DeepSeekModelCatalog"]

_CATALOG_TTL_SECONDS = 15 * 60
_MAX_CATALOG_ENTRIES = 500


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class DeepSeekModelCatalog:
    def __init__(self) -> None:
        self._cached: list[NormalizedProviderModel] = []
        self._expires_at: float = 0.0
        self._revision: int = 0

    def list_models(
        self,
        fetch_models_fn,
        *,
        force_refresh: bool = False,
    ) -> list[NormalizedProviderModel]:
        now_mono = time.monotonic()
        if not force_refresh and self._cached and now_mono < self._expires_at:
            return list(self._cached)

        try:
            data = fetch_models_fn()
            items = data.get("data")
            if not isinstance(items, list):
                raise ProviderError("provider-protocol-error", "DeepSeek models response missing data list.")
            self._revision += 1
            discovered_at = _now()
            models: list[NormalizedProviderModel] = []
            for entry in items[:_MAX_CATALOG_ENTRIES]:
                if not isinstance(entry, dict):
                    continue
                mid = str(entry.get("id") or "").strip()
                if not mid:
                    continue
                models.append(
                    NormalizedProviderModel(
                        provider_id="deepseek",
                        provider_model_id=mid,
                        display_name=mid,
                        description=None,
                        input_token_limit=None,
                        output_token_limit=None,
                        supported_generation_modes=("chat",),
                        streaming_supported=True,
                        system_instruction_supported=True,
                        json_output_supported=True,
                        status="active",
                        catalog_revision=self._revision,
                        discovered_at=discovered_at,
                    )
                )
            self._cached = models
            self._expires_at = now_mono + _CATALOG_TTL_SECONDS
            return list(models)
        except ProviderError:
            if self._cached:
                return [
                    NormalizedProviderModel(
                        provider_id=m.provider_id,
                        provider_model_id=m.provider_model_id,
                        display_name=m.display_name,
                        description=m.description,
                        input_token_limit=m.input_token_limit,
                        output_token_limit=m.output_token_limit,
                        supported_generation_modes=m.supported_generation_modes,
                        streaming_supported=m.streaming_supported,
                        system_instruction_supported=m.system_instruction_supported,
                        json_output_supported=m.json_output_supported,
                        status="stale",
                        catalog_revision=m.catalog_revision,
                        discovered_at=m.discovered_at,
                    )
                    for m in self._cached
                ]
            raise
