"""Runtime metadata response models."""
from __future__ import annotations
import platform
import sys
from typing import Literal
from pydantic import Field
from sovereign_backend.models.common import FrozenModel
from sovereign_backend.constants import SERVICE_NAME, API_PROTOCOL_VERSION
from sovereign_backend.version import BACKEND_VERSION

__all__ = ["CapabilityStatus", "RuntimeMetadataResponse"]

CapabilityStatusValue = Literal["not-configured", "disabled", "active"]


class CapabilityStatus(FrozenModel):
    """Truthful capability status for all planned subsystems."""
    database: CapabilityStatusValue = "not-configured"
    models: CapabilityStatusValue = "not-configured"
    providers: CapabilityStatusValue = "disabled"
    agents: CapabilityStatusValue = "not-configured"
    tools: CapabilityStatusValue = "not-configured"
    memory: CapabilityStatusValue = "not-configured"


def build_capability_status(db_manager: object | None = None) -> "CapabilityStatus":
    """Build accurate capability status from the current database manager state."""
    db_value: CapabilityStatusValue = "not-configured"
    if db_manager is not None:
        try:
            status = getattr(db_manager, "status", "not-configured")
            db_value = "active" if status == "ready" else "not-configured"
        except Exception:
            pass
    return CapabilityStatus(database=db_value)


class RuntimeMetadataResponse(FrozenModel):
    """
    Authenticated runtime metadata.
    No environment variables. No auth token. No home directory.
    No hostname. No file paths. No installed package list.
    """
    service: str = SERVICE_NAME
    backend_version: str = BACKEND_VERSION
    api_protocol_version: str = API_PROTOCOL_VERSION
    python_version: str = Field(default_factory=lambda: sys.version.split()[0])
    platform_family: str = Field(default_factory=lambda: sys.platform)
    architecture: str = Field(default_factory=lambda: platform.machine())
    process_id: int
    bound_host: str
    bound_port: int
    enable_api_docs: bool
    service_status: str
    capabilities: CapabilityStatus = Field(default_factory=CapabilityStatus)
