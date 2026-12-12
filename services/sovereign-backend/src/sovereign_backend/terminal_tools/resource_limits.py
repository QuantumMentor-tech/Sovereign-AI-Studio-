"""
Resource limits for Step 53 sandboxed terminal executions.
Hard limits cannot be increased from renderer.
"""
from __future__ import annotations

from dataclasses import dataclass

HARD_MAX_CPU_SECONDS = 600
HARD_MAX_WALL_SECONDS = 600
HARD_MAX_MEMORY_MIB = 2048
HARD_MAX_PROCESSES = 64
HARD_MAX_OPEN_FILES = 256
HARD_MAX_OUTPUT_BYTES = 10 * 1024 * 1024
HARD_MAX_DISK_GROWTH_MIB = 250


@dataclass(frozen=True)
class ResourceLimits:
    cpu_seconds: int = 300
    wall_seconds: int = 300
    memory_mib: int = 1024
    max_processes: int = 32
    open_files: int = 128
    max_output_bytes: int = HARD_MAX_OUTPUT_BYTES
    disk_growth_mib: int = 128

    def clamp(self) -> ResourceLimits:
        return ResourceLimits(
            cpu_seconds=min(max(1, self.cpu_seconds), HARD_MAX_CPU_SECONDS),
            wall_seconds=min(max(1, self.wall_seconds), HARD_MAX_WALL_SECONDS),
            memory_mib=min(max(64, self.memory_mib), HARD_MAX_MEMORY_MIB),
            max_processes=min(max(1, self.max_processes), HARD_MAX_PROCESSES),
            open_files=min(max(16, self.open_files), HARD_MAX_OPEN_FILES),
            max_output_bytes=min(max(1024, self.max_output_bytes), HARD_MAX_OUTPUT_BYTES),
            disk_growth_mib=min(max(16, self.disk_growth_mib), HARD_MAX_DISK_GROWTH_MIB),
        )
