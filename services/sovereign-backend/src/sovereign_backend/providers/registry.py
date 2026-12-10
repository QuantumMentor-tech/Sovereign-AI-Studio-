"""
Canonical external LLM provider registry — Step 38.
Rejects duplicate provider IDs. No parallel registries.
"""
from __future__ import annotations
from typing import Optional

from sovereign_backend.providers.base import BaseProviderAdapter

__all__ = ["ProviderRegistry", "build_default_provider_registry"]


class ProviderRegistry:
    def __init__(self) -> None:
        self._adapters: dict[str, BaseProviderAdapter] = {}

    def register(self, adapter: BaseProviderAdapter) -> None:
        if not adapter.provider_id:
            raise ValueError("provider_id is required")
        if adapter.provider_id in self._adapters:
            raise ValueError(f"Duplicate provider registration: {adapter.provider_id}")
        self._adapters[adapter.provider_id] = adapter

    def get(self, provider_id: str) -> Optional[BaseProviderAdapter]:
        return self._adapters.get(provider_id)

    def all_adapters(self) -> list[BaseProviderAdapter]:
        return list(self._adapters.values())

    @property
    def count(self) -> int:
        return len(self._adapters)


def build_default_provider_registry() -> ProviderRegistry:
    """Build the canonical external provider registry."""
    from sovereign_backend.providers.openai import OpenAIProviderAdapter
    from sovereign_backend.providers.anthropic import AnthropicProviderAdapter
    from sovereign_backend.providers.gemini import GoogleGeminiProviderAdapter
    from sovereign_backend.providers.deepseek import DeepSeekProviderAdapter

    registry = ProviderRegistry()
    registry.register(OpenAIProviderAdapter())
    registry.register(AnthropicProviderAdapter())
    registry.register(GoogleGeminiProviderAdapter())
    registry.register(DeepSeekProviderAdapter())
    return registry
