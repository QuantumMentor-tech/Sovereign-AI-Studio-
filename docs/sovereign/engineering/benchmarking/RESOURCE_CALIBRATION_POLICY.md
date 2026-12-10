# Resource Calibration Policy

- Calibrations are stored in `sovereign_resource_calibrations` (at most 5 records per `model_profile_id`).
- If `observed_peak_memory_bytes` is unavailable or non-positive, no calibration is created.
- `calibrated_minimum_bytes = observed_peak_memory_bytes`
- `calibrated_recommended_bytes = int(observed_peak_memory_bytes * 1.15)`
- `calibration_ratio = observed_peak_memory_bytes / predicted_peak_memory_bytes` (when predicted > 0).
- Confidence: `low` (< 2 samples), `medium` (2–3 samples), `high` (4+ samples).
- Calibrations expire after 24 hours and never silently modify saved model profiles.
