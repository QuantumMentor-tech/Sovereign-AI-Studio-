"""
Windows hardware adapter — Step 31.
Uses stdlib + ctypes. No wmic. No PowerShell. No PII.
"""
from __future__ import annotations
import os
import platform
import sys
from typing import Optional

from sovereign_backend.hardware.models import CpuCapability
from sovereign_backend.hardware.normalization import normalize_architecture, safe_int
from sovereign_backend.hardware.platforms.common import detect_cpu_common

__all__ = ["detect_cpu_windows"]


def detect_cpu_windows() -> CpuCapability:
    """
    Detect Windows CPU info via stdlib and optional ctypes.
    No wmic. No PowerShell. No serial numbers.
    """
    base = detect_cpu_common()

    arch = normalize_architecture(platform.machine())
    logical = safe_int(os.cpu_count(), None)

    # Try to get vendor/model from platform.processor()
    # platform.processor() is safe on Windows — returns CPU brand string
    raw_processor = platform.processor()
    vendor: str | None = None
    model_name: str | None = None

    if raw_processor:
        from sovereign_backend.hardware.normalization import normalize_cpu_vendor
        from sovereign_backend.hardware.privacy import scrub_string
        model_name = scrub_string(raw_processor)
        vendor = normalize_cpu_vendor(raw_processor)

    # Detect AVX/AVX2 via os module on Python 3.14+
    inst_hints: list[str] = []
    try:
        cpu_features = getattr(os, 'cpu_features', None)
        if cpu_features:
            features = cpu_features()
            if hasattr(features, 'avx2') and features.avx2:
                inst_hints.append('avx2')
                inst_hints.append('avx')
                inst_hints.append('sse4_2')
            elif hasattr(features, 'avx') and features.avx:
                inst_hints.append('avx')
                inst_hints.append('sse4_2')
    except Exception:
        pass

    return CpuCapability(
        architecture=arch,
        logical_core_count=logical,
        physical_core_count=base.physical_core_count,
        vendor=vendor,
        model_name=model_name,
        instruction_set_hints=inst_hints,
        confidence="reported" if logical else "unknown",
    )
