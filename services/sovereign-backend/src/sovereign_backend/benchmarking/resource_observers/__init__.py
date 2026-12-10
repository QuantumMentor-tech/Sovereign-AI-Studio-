"""
Static resource-observer registry — Step 37.
"""
from __future__ import annotations
import sys

from sovereign_backend.benchmarking.resource_observers.base import (
    BaseResourceObserver,
    BoundedResourceSampler,
    ProcessMemorySample,
    ResourceObservationSummary,
)
from sovereign_backend.benchmarking.resource_observers.windows import WindowsResourceObserver
from sovereign_backend.benchmarking.resource_observers.linux import LinuxResourceObserver
from sovereign_backend.benchmarking.resource_observers.macos import MacOSResourceObserver
from sovereign_backend.benchmarking.resource_observers.accelerator import observe_accelerator_memory_bytes

__all__ = [
    "BaseResourceObserver",
    "BoundedResourceSampler",
    "ProcessMemorySample",
    "ResourceObservationSummary",
    "WindowsResourceObserver",
    "LinuxResourceObserver",
    "MacOSResourceObserver",
    "observe_accelerator_memory_bytes",
    "get_platform_observer",
]


def get_platform_observer(platform: str | None = None) -> BaseResourceObserver:
    """Return the static platform resource observer without dynamic plugin loading."""
    target = platform or sys.platform
    if target == "win32":
        return WindowsResourceObserver()
    if target == "darwin":
        return MacOSResourceObserver()
    return LinuxResourceObserver()
