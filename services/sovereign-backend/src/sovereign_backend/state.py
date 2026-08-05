"""
Service runtime state.
Typed state object that tracks the lifecycle of the backend service.
Does not store authentication tokens, environment data, or user data.
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from typing import Literal

from sovereign_backend.version import API_PROTOCOL_VERSION, BACKEND_VERSION

ServiceStatus = Literal["starting", "ready", "stopping", "stopped", "failed"]

__all__ = ["ServiceState", "ServiceStatus"]


@dataclass
class ServiceState:
    """Mutable runtime state for the backend service instance."""

    status: ServiceStatus = "starting"
    startup_time_utc: str = ""
    startup_monotonic: float = field(default_factory=time.monotonic)
    is_ready: bool = False
    is_shutting_down: bool = False
    bound_host: str = "127.0.0.1"
    bound_port: int = 0
    process_id: int = field(default_factory=os.getpid)
    backend_version: str = BACKEND_VERSION
    api_protocol_version: str = API_PROTOCOL_VERSION

    def mark_ready(self, host: str, port: int) -> None:
        """Transition to the ready state after successful startup."""
        import datetime

        self.bound_host = host
        self.bound_port = port
        self.is_ready = True
        self.is_shutting_down = False
        self.status = "ready"
        self.startup_time_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()

    def mark_stopping(self) -> None:
        """Transition to the stopping state."""
        self.is_ready = False
        self.is_shutting_down = True
        self.status = "stopping"

    def mark_stopped(self) -> None:
        """Transition to the stopped state."""
        self.is_ready = False
        self.is_shutting_down = False
        self.status = "stopped"

    def mark_failed(self) -> None:
        """Transition to the failed state."""
        self.is_ready = False
        self.is_shutting_down = False
        self.status = "failed"
