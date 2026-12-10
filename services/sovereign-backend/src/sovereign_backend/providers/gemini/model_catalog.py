"""
Gemini dynamic model catalog normalization and 15-minute in-memory cache — Step 41.
Never hardcodes a permanent model list and never infers context limits from model names.
"""
from __future__ import annotations
import time
from datetime import datetime, timezone
from typing import Any, Optional

from sovereign_backend.providers.gemini.models import (
    CATALOG_CACHE_TTL_SECONDS,
    GEMINI_PROVIDER_ID,
    MAX_CATALOG_ENTRIES,
)
from sovereign_backend.providers.models import NormalizedProviderModel, ProviderError

__all__ = ["GeminiModelCatalog"]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def normalize_gemini_model_entry(
    entry: dict[str, Any],
    *,
    catalog_revision: int,
    discovered_at: str,
) -> Optional[NormalizedProviderModel]:
    raw_name = str(entry.get("name") or "").strip()
    if not raw_name:
        return None
    # Official API returns "models/<id>"; strip prefix for provider_model_id
    model_id = raw_name[7:] if raw_name.startswith("models/") else raw_name
    display_name = str(entry.get("displayName") or model_id)
    description = str(entry.get("description")) if entry.get("description") is not None else None
    input_limit = entry.get("inputTokenLimit") if isinstance(entry.get("inputTokenLimit"), int) else None
    output_limit = entry.get("outputTokenLimit") if isinstance(entry.get("outputTokenLimit"), int) else None

    methods_raw = entry.get("supportedGenerationMethods")
    methods = tuple(str(m) for m in methods_raw) if isinstance(methods_raw, list) else ()
    streaming_supported: Optional[bool] = (
        "streamGenerateContent" in methods if methods else None
    )

    return NormalizedProviderModel(
        provider_id=GEMINI_PROVIDER_ID,
        provider_model_id=model_id,
        display_name=display_name,
        description=description,
        input_token_limit=input_limit,
        output_token_limit=output_limit,
        supported_generation_modes=methods if methods else ("generateContent",),
        streaming_supported=streaming_supported,
        system_instruction_supported=True,
        json_output_supported=True,
        status="active",
        catalog_revision=catalog_revision,
        discovered_at=discovered_at,
    )


class GeminiModelCatalog:
    def __init__(self) -> None:
        self._cached: list[NormalizedProviderModel] = []
        self._expires_at: float = 0.0
        self._revision: int = 0

    def get_cached_model(self, model_id: str) -> Optional[NormalizedProviderModel]:
        for m in self._cached:
            if m.provider_model_id == model_id:
                return m
        return None

    def list_models(
        self,
        fetch_page,
        *,
        force_refresh: bool = False,
    ) -> list[NormalizedProviderModel]:
        now_mono = time.monotonic()
        if not force_refresh and self._cached and now_mono < self._expires_at:
            return list(self._cached)

        try:
            collected: list[NormalizedProviderModel] = []
            page_token: Optional[str] = None
            self._revision += 1
            discovered_at = _now()

            while len(collected) < MAX_CATALOG_ENTRIES:
                data = fetch_page(page_token)
                items = data.get("models")
                if not isinstance(items, list):
                    raise ProviderError(
                        "provider-protocol-error",
                        "Google Gemini models response missing models list.",
                    )
                for entry in items:
                    if len(collected) >= MAX_CATALOG_ENTRIES:
                        break
                    if not isinstance(entry, dict):
                        continue
                    norm = normalize_gemini_model_entry(
                        entry,
                        catalog_revision=self._revision,
                        discovered_at=discovered_at,
                    )
                    if norm is not None:
                        collected.append(norm)
                next_tok = data.get("nextPageToken")
                if not next_tok or not isinstance(next_tok, str):
                    break
                page_token = next_tok

            self._cached = collected
            self._expires_at = now_mono + CATALOG_CACHE_TTL_SECONDS
            return list(collected)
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

    @property
    def is_stale(self) -> bool:
        return bool(self._cached) and time.monotonic() >= self._expires_at

    def clear(self) -> None:
        self._cached = []
        self._expires_at = 0.0
