"""
Profile-specific resource estimate calibration — Step 37.
Calibrates memory estimates from observed benchmark measurements without
storing hardware fingerprints or silently mutating profiles.
"""
from __future__ import annotations
import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional

from sovereign_backend.benchmarking.models import (
    ESTIMATE_VERSION,
    ResourceCalibrationRecord,
)

__all__ = ["CALIBRATION_TTL_HOURS", "compute_calibration"]

CALIBRATION_TTL_HOURS = 24


def compute_calibration(
    *,
    model_profile_id: str,
    profile_revision: int,
    benchmark_run_id: str,
    predicted_peak_memory_bytes: Optional[int],
    observed_peak_memory_bytes: Optional[int],
    sample_count: int,
) -> Optional[ResourceCalibrationRecord]:
    """
    Create a calibrated memory estimate when observed peak memory is available.
    Returns None when observed memory is unknown or non-positive.
    """
    if observed_peak_memory_bytes is None or observed_peak_memory_bytes <= 0:
        return None
    if sample_count <= 0:
        return None

    ratio: Optional[float] = None
    if predicted_peak_memory_bytes is not None and predicted_peak_memory_bytes > 0:
        ratio = round(observed_peak_memory_bytes / predicted_peak_memory_bytes, 4)

    calibrated_min = int(observed_peak_memory_bytes)
    calibrated_rec = int(observed_peak_memory_bytes * 1.15)

    if sample_count < 2:
        confidence = "low"
    elif sample_count < 4:
        confidence = "medium"
    else:
        confidence = "high"

    now = datetime.now(timezone.utc)
    expires = now + timedelta(hours=CALIBRATION_TTL_HOURS)

    return ResourceCalibrationRecord(
        calibration_id=str(uuid.uuid4()),
        model_profile_id=model_profile_id,
        profile_revision=profile_revision,
        benchmark_run_id=benchmark_run_id,
        estimate_version=ESTIMATE_VERSION,
        predicted_peak_memory_bytes=predicted_peak_memory_bytes,
        observed_peak_memory_bytes=observed_peak_memory_bytes,
        calibrated_minimum_bytes=calibrated_min,
        calibrated_recommended_bytes=calibrated_rec,
        calibration_ratio=ratio,
        confidence=confidence,
        sample_count=sample_count,
        created_at=now.isoformat(),
        expires_at=expires.isoformat(),
    )
