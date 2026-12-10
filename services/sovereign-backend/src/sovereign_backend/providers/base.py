"""
Abstract base class for unified external LLM provider adapters — Step 38.
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Callable

from sovereign_backend.providers.cancellation import ProviderCancellationToken
from sovereign_backend.providers.models import (
    NormalizedProviderModel,
    ProviderCapabilities,
    ProviderGenerateRequest,
    ProviderGenerateResponse,
    ProviderProbeResult,
    ProviderStreamEvent,
)

__all__ = ["BaseProviderAdapter"]


class BaseProviderAdapter(ABC):
    provider_id: str
    display_name: str
    api_surface_version: str
    capabilities: ProviderCapabilities
    allowed_origins: tuple[str, ...]

    @abstractmethod
    def probe(self, credential: str) -> ProviderProbeResult:
        """Probe provider availability using a session credential."""

    @abstractmethod
    def list_models(
        self,
        credential: str,
        *,
        force_refresh: bool = False,
    ) -> list[NormalizedProviderModel]:
        """Discover or return cached normalized models."""

    @abstractmethod
    def generate(
        self,
        request: ProviderGenerateRequest,
        credential: str,
        cancellation: ProviderCancellationToken,
    ) -> ProviderGenerateResponse:
        """Execute one bounded non-streaming text generation."""

    @abstractmethod
    def generate_stream(
        self,
        request: ProviderGenerateRequest,
        credential: str,
        cancellation: ProviderCancellationToken,
        on_event: Callable[[ProviderStreamEvent], None],
    ) -> ProviderGenerateResponse:
        """Execute one bounded streaming text generation."""
