"""
Runtime resource guard — Step 33.
Advisory memory checks before inference execution.
Never blocks solely because no GPU exists.
"""
from __future__ import annotations
from typing import Optional

from sovereign_backend.runtime.models import ResourceAdvisoryState

__all__ = ["ResourceGuard", "check_resource_advisory"]

# Rough heuristic: file size × 1.25 as estimated peak memory
_MEMORY_FACTOR = 1.25
# Critical threshold: block if estimate exceeds available × this ratio
_BLOCK_RATIO = 0.95


class ResourceGuard:
    """Advisory resource checker. Never prevents CPU use for lack of GPU."""

    def __init__(
        self,
        total_memory_bytes: Optional[int] = None,
        available_memory_bytes: Optional[int] = None,
    ) -> None:
        self._total = total_memory_bytes
        self._available = available_memory_bytes

    def check(
        self,
        model_size_bytes: Optional[int],
        warnings: list[str],
    ) -> ResourceAdvisoryState:
        """Return advisory state. Appends warnings to provided list."""
        if model_size_bytes is None or model_size_bytes <= 0:
            warnings.append("Model size unknown — cannot verify memory fit.")
            return "unknown"

        estimated = int(model_size_bytes * _MEMORY_FACTOR)

        if self._available is None:
            warnings.append("Available memory unknown — proceeding with caution.")
            return "warning"

        ratio = estimated / max(self._available, 1)
        if ratio >= _BLOCK_RATIO:
            warnings.append(
                f"Estimated memory requirement ({estimated // 1024 // 1024} MiB) "
                f"may exceed available memory ({self._available // 1024 // 1024} MiB). "
                "Execution may fail or degrade system performance."
            )
            return "blocked"
        elif ratio >= 0.70:
            warnings.append(
                f"Estimated memory usage is high ({int(ratio * 100)}% of available)."
            )
            return "warning"

        return "safe"


def check_resource_advisory(
    model_size_bytes: Optional[int],
    total_memory_bytes: Optional[int],
    available_memory_bytes: Optional[int],
    warnings: list[str],
) -> ResourceAdvisoryState:
    guard = ResourceGuard(total_memory_bytes, available_memory_bytes)
    return guard.check(model_size_bytes, warnings)
