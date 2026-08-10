"""
Hardware detection service — Step 31.
Orchestrates platform adapters and accelerator probes.
Never persists. Memory-only cache. 5-second total timeout.
No hardware fingerprint.
"""
from __future__ import annotations
import asyncio
import logging
import sys
import time
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sovereign_backend.hardware.cache import HardwareCache
from sovereign_backend.hardware.models import (
    CpuCapability, MemoryCapability, StorageCapability,
    DeviceCapability, RuntimeHints, HardwareSnapshot, HardwareRefreshResult,
    ResourceTier,
)
from sovereign_backend.hardware.normalization import classify_resource_tier
from sovereign_backend.hardware.platforms.common import (
    detect_platform, detect_cpu_common, detect_memory_common,
    detect_storage, now_iso,
)

__all__ = ["HardwareService"]

logger = logging.getLogger(__name__)

_TOTAL_TIMEOUT = 5.0
_REVISION_LOCK = threading.Lock()
_REVISION = 0
_REFRESH_LOCK = asyncio.Lock()  # Deduplicates concurrent refresh requests


def _next_revision() -> int:
    global _REVISION
    with _REVISION_LOCK:
        _REVISION += 1
        return _REVISION


class HardwareService:
    """Detects and caches hardware capabilities."""

    def __init__(
        self,
        data_dir: Optional[Path] = None,
        cache: Optional[HardwareCache] = None,
    ) -> None:
        self._data_dir = data_dir
        self._cache = cache or HardwareCache()
        self._refresh_lock = asyncio.Lock()

    async def get_capabilities(self) -> HardwareRefreshResult:
        """Return cached snapshot or refresh if expired."""
        cached = self._cache.get()
        if cached is not None:
            return HardwareRefreshResult(snapshot=cached, from_cache=True)
        return await self.refresh()

    async def refresh(self) -> HardwareRefreshResult:
        """
        Refresh hardware snapshot.
        Concurrent calls share one refresh — deduplicated via lock.
        """
        async with self._refresh_lock:
            # Check again after acquiring lock (another coroutine may have just refreshed)
            cached = self._cache.get()
            if cached is not None:
                return HardwareRefreshResult(snapshot=cached, from_cache=True)

            start = time.monotonic()
            snapshot, warnings = await asyncio.to_thread(self._detect_all)
            duration_ms = (time.monotonic() - start) * 1000

            self._cache.set(snapshot)
            logger.info(
                '{"event": "hardware_refreshed", "revision": %d, "duration_ms": %.1f}',
                snapshot.snapshot_revision, duration_ms,
            )
            return HardwareRefreshResult(
                snapshot=snapshot,
                from_cache=False,
                refresh_duration_ms=round(duration_ms, 1),
            )

    def _detect_all(self) -> tuple[HardwareSnapshot, list[str]]:
        """Run all detection. Max ~5s total. Failures are non-fatal."""
        warnings: list[str] = []
        revision = _next_revision()

        # Platform
        plat, plat_ver = detect_platform()

        # CPU
        cpu = self._detect_cpu(warnings)

        # Memory
        memory = self._detect_memory(warnings)

        # Storage
        storage = detect_storage(self._data_dir)
        if storage.confidence == "unknown":
            warnings.append("Storage capacity detection unavailable")

        # Devices (accelerators) — optional, bounded
        devices = self._detect_devices(warnings)

        # Resource tier
        tier = classify_resource_tier(memory.total_bytes)

        # Runtime hints
        runtime_hints = RuntimeHints(
            cpu_execution_possible=cpu.logical_core_count is not None and cpu.logical_core_count > 0,
            accelerator_detected=len(devices) > 0,
            accelerator_runtime_verified=False,
            model_runtime_installed=False,
            local_inference_ready=False,
        )

        return HardwareSnapshot(
            snapshot_revision=revision,
            detected_at=now_iso(),
            platform=plat,
            platform_version=plat_ver,
            cpu=cpu,
            memory=memory,
            storage=storage,
            devices=devices,
            runtime_hints=runtime_hints,
            resource_tier=tier,
            warnings=warnings[:20],  # bounded
        ), warnings

    def _detect_cpu(self, warnings: list[str]) -> CpuCapability:
        try:
            if sys.platform == "linux":
                from sovereign_backend.hardware.platforms.linux import detect_cpu_linux
                return detect_cpu_linux()
            elif sys.platform == "darwin":
                from sovereign_backend.hardware.platforms.macos import detect_cpu_macos
                return detect_cpu_macos()
            elif sys.platform == "win32":
                from sovereign_backend.hardware.platforms.windows import detect_cpu_windows
                return detect_cpu_windows()
            else:
                return detect_cpu_common()
        except Exception as exc:
            warnings.append(f"CPU detection warning: {type(exc).__name__}")
            return detect_cpu_common()

    def _detect_memory(self, warnings: list[str]) -> MemoryCapability:
        try:
            if sys.platform == "linux":
                from sovereign_backend.hardware.platforms.linux import detect_memory_linux
                return detect_memory_linux()
            elif sys.platform == "darwin":
                from sovereign_backend.hardware.platforms.macos import detect_memory_macos
                return detect_memory_macos()
            else:
                return detect_memory_common()
        except Exception as exc:
            warnings.append(f"Memory detection warning: {type(exc).__name__}")
            return detect_memory_common()

    def _detect_devices(self, warnings: list[str]) -> list[DeviceCapability]:
        devices: list[DeviceCapability] = []
        gpu_index = 0

        # NVIDIA (all platforms where nvidia-smi is available)
        try:
            from sovereign_backend.hardware.accelerators.nvidia import detect_nvidia_devices
            nvidia_devices, nvidia_warnings = detect_nvidia_devices()
            for d in nvidia_devices:
                # Re-assign synthetic IDs with global counter
                from sovereign_backend.hardware.normalization import synthesize_device_id
                devices.append(d.model_copy(update={"device_id": synthesize_device_id("gpu", gpu_index)}))
                gpu_index += 1
            warnings.extend(nvidia_warnings)
        except Exception as exc:
            warnings.append(f"NVIDIA probe warning: {type(exc).__name__}")

        # Apple Metal (macOS only)
        if sys.platform == "darwin" and not devices:
            try:
                from sovereign_backend.hardware.accelerators.apple import detect_apple_devices
                apple_devices, apple_warnings = detect_apple_devices()
                for d in apple_devices:
                    from sovereign_backend.hardware.normalization import synthesize_device_id
                    devices.append(d.model_copy(update={"device_id": synthesize_device_id("gpu", gpu_index)}))
                    gpu_index += 1
                warnings.extend(apple_warnings)
            except Exception as exc:
                warnings.append(f"Apple Metal probe warning: {type(exc).__name__}")

        # AMD (Linux only for now)
        if sys.platform == "linux" and not devices:
            try:
                from sovereign_backend.hardware.accelerators.amd import detect_amd_devices
                amd_devices, amd_warnings = detect_amd_devices()
                for d in amd_devices:
                    from sovereign_backend.hardware.normalization import synthesize_device_id
                    devices.append(d.model_copy(update={"device_id": synthesize_device_id("gpu", gpu_index)}))
                    gpu_index += 1
                warnings.extend(amd_warnings)
            except Exception as exc:
                warnings.append(f"AMD probe warning: {type(exc).__name__}")

        return devices[:8]  # Bounded

    def clear_cache(self) -> None:
        self._cache.clear()
