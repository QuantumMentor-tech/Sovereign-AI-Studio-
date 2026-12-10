"""
Base adapter interface — Step 33.
All production adapters implement this interface.
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional, TYPE_CHECKING

from sovereign_backend.runtime.models import (
    AdapterInfo, AdapterProbeResult, ModelCompatibilityResult,
    GenerateOnceRequest, GenerateOnceResult,
)

if TYPE_CHECKING:
    from sovereign_backend.jobs.execution_context import ExecutionContext

__all__ = ["BaseRuntimeAdapter"]


class BaseRuntimeAdapter(ABC):
    """Abstract base for all runtime adapters."""

    @property
    @abstractmethod
    def adapter_id(self) -> str: ...

    @property
    @abstractmethod
    def display_name(self) -> str: ...

    @property
    @abstractmethod
    def adapter_version(self) -> str: ...

    @property
    @abstractmethod
    def supported_package_kinds(self) -> list[str]: ...

    @property
    @abstractmethod
    def supported_compute_hints(self) -> list[str]: ...

    @abstractmethod
    def probe(self) -> AdapterProbeResult:
        """Check availability of this runtime. Must be fast and non-blocking."""
        ...

    @abstractmethod
    def resolve_compatibility(
        self,
        model_id: str,
        model_source_path: str,
        package_kind: str,
        model_size_bytes: Optional[int],
        metadata: Optional[dict],
        hardware_snapshot: Optional[dict],
    ) -> ModelCompatibilityResult:
        """Resolve model compatibility. Never loads weights."""
        ...

    @abstractmethod
    def generate_once(
        self,
        request: GenerateOnceRequest,
        model_source_path: str,
        ctx: Optional["ExecutionContext"],
    ) -> GenerateOnceResult:
        """Execute one bounded inference. Synchronous. Must respect limits."""
        ...

    def generate_stream(
        self,
        request: GenerateOnceRequest,
        model_source_path: str,
        on_delta,
        cancellation_context=None,
        profile_options=None,
    ) -> GenerateOnceResult:
        """Stream ordered UTF-8 text deltas through on_delta(text_delta)."""
        result = self.generate_once(request, model_source_path, cancellation_context)
        if result.text:
            on_delta(result.text)
        return result

    def dispose(self) -> None:
        """Release any held resources. Called after generation or on error."""
        pass

    def health(self) -> dict:
        """Return safe health dict for health checks."""
        return {"adapter_id": self.adapter_id, "status": "unknown"}
