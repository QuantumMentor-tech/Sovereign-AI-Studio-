"""
Base resource observer and bounded background sampler — Step 37.
Monitors only owned processes. Never enumerates unrelated processes or exposes PIDs.
"""
from __future__ import annotations
import statistics
import threading
import time
from abc import ABC, abstractmethod
from collections import deque
from dataclasses import dataclass
from typing import Optional

from sovereign_backend.benchmarking.models import (
    MAX_RETAINED_SAMPLES_PER_METRIC,
    POLLING_INTERVAL_MS,
    MetricConfidence,
)

__all__ = [
    "ProcessMemorySample",
    "ResourceObservationSummary",
    "BaseResourceObserver",
    "BoundedResourceSampler",
]


@dataclass(frozen=True)
class ProcessMemorySample:
    rss_bytes: Optional[int]
    confidence: MetricConfidence
    warning: Optional[str] = None


@dataclass(frozen=True)
class ResourceObservationSummary:
    peak_memory_bytes: Optional[int]
    steady_memory_bytes: Optional[int]
    accelerator_peak_memory_bytes: Optional[int]
    memory_confidence: MetricConfidence
    accelerator_confidence: MetricConfidence
    sample_count: int
    warnings: tuple[str, ...] = ()


class BaseResourceObserver(ABC):
    """Abstract observer for a single owned process (or current backend process)."""

    observer_name: str = "base"

    @abstractmethod
    def sample_process_memory(self, owned_pid: Optional[int] = None) -> ProcessMemorySample:
        """Sample RSS/working-set memory in bytes for the owned process only."""

    def get_system_available_memory_bytes(self) -> Optional[int]:
        """Return safe available system memory in bytes, or None."""
        return None


class BoundedResourceSampler:
    """
    Bounded 250 ms polling sampler retaining at most 4,800 samples per metric.
    Guarantees clean stop() with no orphan thread.
    """

    def __init__(
        self,
        observer: BaseResourceObserver,
        *,
        owned_pid: Optional[int] = None,
        polling_interval_ms: int = POLLING_INTERVAL_MS,
        max_samples: int = MAX_RETAINED_SAMPLES_PER_METRIC,
        accelerator_probe=None,
    ) -> None:
        self._observer = observer
        self._owned_pid = owned_pid
        self._interval_s = max(0.05, polling_interval_ms / 1000.0)
        self._max_samples = max(1, max_samples)
        self._accelerator_probe = accelerator_probe

        self._rss_samples: deque[int] = deque(maxlen=self._max_samples)
        self._accel_samples: deque[int] = deque(maxlen=self._max_samples)
        self._warnings: list[str] = []
        self._last_mem_confidence: MetricConfidence = "unavailable"
        self._last_accel_confidence: MetricConfidence = "unavailable"

        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._lock = threading.Lock()
        self._active = False

    def start(self) -> None:
        with self._lock:
            if self._active:
                return
            self._stop_event.clear()
            self._active = True
            self._thread = threading.Thread(
                target=self._run_loop,
                name="sovereign-resource-observer",
                daemon=True,
            )
            self._thread.start()

    def is_active(self) -> bool:
        with self._lock:
            return self._active and self._thread is not None and self._thread.is_alive()

    def record_once(self) -> None:
        """Take one bounded sample synchronously (also used in deterministic tests)."""
        sample = self._observer.sample_process_memory(self._owned_pid)
        with self._lock:
            self._last_mem_confidence = sample.confidence
            if sample.rss_bytes is not None and sample.rss_bytes > 0:
                self._rss_samples.append(sample.rss_bytes)
            if sample.warning and sample.warning not in self._warnings:
                self._warnings.append(sample.warning)

            if self._accelerator_probe is not None:
                try:
                    accel_bytes, accel_conf, accel_warn = self._accelerator_probe()
                    self._last_accel_confidence = accel_conf
                    if accel_bytes is not None and accel_bytes > 0:
                        self._accel_samples.append(accel_bytes)
                    if accel_warn and accel_warn not in self._warnings:
                        self._warnings.append(accel_warn)
                except Exception:
                    if "accelerator-observer-error" not in self._warnings:
                        self._warnings.append("accelerator-observer-error")

    def _run_loop(self) -> None:
        while not self._stop_event.is_set():
            self.record_once()
            if self._stop_event.wait(self._interval_s):
                break

    def stop(self) -> ResourceObservationSummary:
        self._stop_event.set()
        thread = self._thread
        if thread is not None and thread.is_alive():
            thread.join(timeout=2.0)
        with self._lock:
            self._active = False
            self._thread = None
            rss = list(self._rss_samples)
            accel = list(self._accel_samples)
            peak = max(rss) if rss else None
            steady = int(statistics.median(rss)) if rss else None
            accel_peak = max(accel) if accel else None
            mem_conf: MetricConfidence = self._last_mem_confidence if rss else "unavailable"
            accel_conf: MetricConfidence = self._last_accel_confidence if accel else "unavailable"
            return ResourceObservationSummary(
                peak_memory_bytes=peak,
                steady_memory_bytes=steady,
                accelerator_peak_memory_bytes=accel_peak,
                memory_confidence=mem_conf,
                accelerator_confidence=accel_conf,
                sample_count=len(rss),
                warnings=tuple(self._warnings),
            )
