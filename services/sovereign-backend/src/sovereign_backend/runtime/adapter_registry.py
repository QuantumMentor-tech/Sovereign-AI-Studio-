"""
Static adapter registry — Step 33.
Statically registered adapters. No plugin scanning. No dynamic imports.
"""
from __future__ import annotations
import logging
from typing import Optional

from sovereign_backend.runtime.adapters.base import BaseRuntimeAdapter

__all__ = ["AdapterRegistry", "build_default_registry"]

logger = logging.getLogger(__name__)


class AdapterRegistry:
    """Ordered static adapter registry."""

    def __init__(self) -> None:
        self._adapters: dict[str, BaseRuntimeAdapter] = {}
        self._order: list[str] = []

    def register(self, adapter: BaseRuntimeAdapter) -> None:
        if adapter.adapter_id in self._adapters:
            raise ValueError(f"Duplicate adapter: {adapter.adapter_id}")
        self._adapters[adapter.adapter_id] = adapter
        self._order.append(adapter.adapter_id)
        logger.debug(
            '{"event": "adapter_registered", "adapter_id": "%s"}',
            adapter.adapter_id,
        )

    def get(self, adapter_id: str) -> Optional[BaseRuntimeAdapter]:
        return self._adapters.get(adapter_id)

    def all_adapters(self) -> list[BaseRuntimeAdapter]:
        return [self._adapters[aid] for aid in self._order]

    @property
    def count(self) -> int:
        return len(self._adapters)


def build_default_registry() -> AdapterRegistry:
    """Build the default production adapter registry."""
    from sovereign_backend.runtime.adapters.llama_cpp import LlamaCppAdapter
    from sovereign_backend.runtime.adapters.transformers import TransformersAdapter

    registry = AdapterRegistry()
    registry.register(LlamaCppAdapter())
    registry.register(TransformersAdapter())
    return registry
