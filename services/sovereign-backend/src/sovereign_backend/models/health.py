"""Health endpoint response models."""
from __future__ import annotations
from typing import Literal
from sovereign_backend.models.common import FrozenModel
from sovereign_backend.constants import SERVICE_NAME, API_PROTOCOL_VERSION

__all__ = ["LivenessResponse", "ReadinessResponse"]


class LivenessResponse(FrozenModel):
    """Minimal public liveness response — no versions, no ports, no state."""
    status: Literal["alive"] = "alive"


class ReadinessResponse(FrozenModel):
    """Authenticated readiness response."""
    status: Literal["ready"] = "ready"
    service: str = SERVICE_NAME
    api_protocol_version: str = API_PROTOCOL_VERSION
