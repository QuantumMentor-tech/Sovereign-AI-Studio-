"""
SQLite repository for model benchmarking runs, statistical results, and calibrations — Step 37.
Uses Step 25 transaction helpers and parameterized SQL. Never stores prompts, outputs, or PIDs.
"""
from __future__ import annotations
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from sovereign_backend.benchmarking.models import (
    MAX_CALIBRATIONS_PER_PROFILE,
    BenchmarkResultRecord,
    BenchmarkRunRecord,
    BenchmarkRunState,
    BenchmarkSuiteId,
    MetricConfidence,
    ResourceCalibrationRecord,
)
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.transactions import write_transaction

__all__ = ["BenchmarkRepository"]

_ACTIVE_STATES = ("queued", "preparing", "warming-up", "running", "cancelling")


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _row_to_run(row) -> BenchmarkRunRecord:
    return BenchmarkRunRecord(
        benchmark_run_id=row["benchmark_run_id"],
        model_id=row["model_id"],
        model_variant_id=row["model_variant_id"],
        model_profile_id=row["model_profile_id"],
        runtime_adapter_id=row["runtime_adapter_id"],
        benchmark_suite=row["benchmark_suite"],
        benchmark_definition_version=row["benchmark_definition_version"],
        state=row["state"],
        profile_revision=row["profile_revision"],
        model_metadata_revision=row["model_metadata_revision"],
        resource_tier=row["resource_tier"],
        logical_core_bucket=row["logical_core_bucket"],
        memory_bucket=row["memory_bucket"],
        compute_backend_hint=row["compute_backend_hint"],
        runtime_version=row["runtime_version"],
        application_version=row["application_version"],
        database_schema_version=row["database_schema_version"],
        started_at=row["started_at"],
        completed_at=row["completed_at"],
        failure_code=row["failure_code"],
        revision=row["revision"],
    )


def _row_to_result(row) -> BenchmarkResultRecord:
    warnings_raw = json.loads(row["warning_codes_json"] or "[]")
    return BenchmarkResultRecord(
        benchmark_result_id=row["benchmark_result_id"],
        benchmark_run_id=row["benchmark_run_id"],
        metric_name=row["metric_name"],
        metric_value=row["metric_value"],
        metric_unit=row["metric_unit"],
        confidence=row["confidence"],
        sample_count=row["sample_count"],
        minimum_value=row["minimum_value"],
        maximum_value=row["maximum_value"],
        mean_value=row["mean_value"],
        median_value=row["median_value"],
        standard_deviation=row["standard_deviation"],
        warning_codes=tuple(str(w) for w in warnings_raw),
        created_at=row["created_at"],
    )


def _row_to_calibration(row) -> ResourceCalibrationRecord:
    return ResourceCalibrationRecord(
        calibration_id=row["calibration_id"],
        model_profile_id=row["model_profile_id"],
        profile_revision=row["profile_revision"],
        benchmark_run_id=row["benchmark_run_id"],
        estimate_version=row["estimate_version"],
        predicted_peak_memory_bytes=row["predicted_peak_memory_bytes"],
        observed_peak_memory_bytes=row["observed_peak_memory_bytes"],
        calibrated_minimum_bytes=row["calibrated_minimum_bytes"],
        calibrated_recommended_bytes=row["calibrated_recommended_bytes"],
        calibration_ratio=row["calibration_ratio"],
        confidence=row["confidence"],
        sample_count=row["sample_count"],
        created_at=row["created_at"],
        expires_at=row["expires_at"],
    )


class BenchmarkRepository:
    def __init__(self, db_path: Path, busy_timeout_ms: int = 5000) -> None:
        self._db_path = db_path
        self._busy_timeout_ms = busy_timeout_ms

    def create_run(
        self,
        *,
        benchmark_run_id: Optional[str] = None,
        model_id: str,
        model_variant_id: Optional[str],
        model_profile_id: str,
        runtime_adapter_id: str,
        benchmark_suite: BenchmarkSuiteId,
        benchmark_definition_version: str,
        state: BenchmarkRunState = "queued",
        profile_revision: int,
        model_metadata_revision: Optional[int] = None,
        resource_tier: Optional[str] = None,
        logical_core_bucket: Optional[str] = None,
        memory_bucket: Optional[str] = None,
        compute_backend_hint: Optional[str] = None,
        runtime_version: Optional[str] = None,
        application_version: Optional[str] = None,
        database_schema_version: Optional[int] = 12,
    ) -> BenchmarkRunRecord:
        run_id = benchmark_run_id or str(uuid.uuid4())
        started_at = _now()
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                """
                INSERT INTO sovereign_benchmark_runs (
                    benchmark_run_id, model_id, model_variant_id, model_profile_id,
                    runtime_adapter_id, benchmark_suite, benchmark_definition_version,
                    state, profile_revision, model_metadata_revision,
                    resource_tier, logical_core_bucket, memory_bucket,
                    compute_backend_hint, runtime_version, application_version,
                    database_schema_version, started_at, completed_at, failure_code, revision
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, NULL, 1)
                """,
                (
                    run_id, model_id, model_variant_id, model_profile_id,
                    runtime_adapter_id, benchmark_suite, benchmark_definition_version,
                    state, profile_revision, model_metadata_revision,
                    resource_tier, logical_core_bucket, memory_bucket,
                    compute_backend_hint, runtime_version, application_version,
                    database_schema_version, started_at,
                ),
            )
            row = conn.execute(
                "SELECT * FROM sovereign_benchmark_runs WHERE benchmark_run_id=?",
                (run_id,),
            ).fetchone()
        return _row_to_run(row)

    def update_run_state(
        self,
        benchmark_run_id: str,
        state: BenchmarkRunState,
        *,
        completed_at: Optional[str] = None,
        failure_code: Optional[str] = None,
        runtime_version: Optional[str] = None,
    ) -> Optional[BenchmarkRunRecord]:
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_benchmark_runs WHERE benchmark_run_id=?",
                (benchmark_run_id,),
            ).fetchone()
            if row is None:
                return None
            new_completed = completed_at if completed_at is not None else row["completed_at"]
            new_failure = failure_code if failure_code is not None else row["failure_code"]
            new_rt_ver = runtime_version if runtime_version is not None else row["runtime_version"]
            conn.execute(
                """
                UPDATE sovereign_benchmark_runs
                SET state=?, completed_at=?, failure_code=?, runtime_version=?, revision=revision + 1
                WHERE benchmark_run_id=?
                """,
                (state, new_completed, new_failure, new_rt_ver, benchmark_run_id),
            )
            updated = conn.execute(
                "SELECT * FROM sovereign_benchmark_runs WHERE benchmark_run_id=?",
                (benchmark_run_id,),
            ).fetchone()
        return _row_to_run(updated) if updated else None

    def get_run(self, benchmark_run_id: str) -> Optional[BenchmarkRunRecord]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                "SELECT * FROM sovereign_benchmark_runs WHERE benchmark_run_id=?",
                (benchmark_run_id,),
            ).fetchone()
        return _row_to_run(row) if row else None

    def list_runs(
        self,
        *,
        model_id: Optional[str] = None,
        model_profile_id: Optional[str] = None,
        benchmark_suite: Optional[str] = None,
        state: Optional[str] = None,
        runtime_adapter_id: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[BenchmarkRunRecord]:
        bounded_limit = max(1, min(int(limit), 100))
        bounded_offset = max(0, int(offset))
        clauses: list[str] = []
        params: list[object] = []

        if model_id:
            clauses.append("model_id = ?")
            params.append(model_id)
        if model_profile_id:
            clauses.append("model_profile_id = ?")
            params.append(model_profile_id)
        if benchmark_suite:
            clauses.append("benchmark_suite = ?")
            params.append(benchmark_suite)
        if state:
            clauses.append("state = ?")
            params.append(state)
        if runtime_adapter_id:
            clauses.append("runtime_adapter_id = ?")
            params.append(runtime_adapter_id)

        where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        sql = (
            f"SELECT * FROM sovereign_benchmark_runs {where} "
            "ORDER BY started_at DESC, rowid DESC LIMIT ? OFFSET ?"
        )
        params.extend([bounded_limit, bounded_offset])

        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            rows = conn.execute(sql, tuple(params)).fetchall()
        return [_row_to_run(r) for r in rows]

    def count_active_runs(self) -> int:
        placeholders = ",".join("?" for _ in _ACTIVE_STATES)
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute(
                f"SELECT COUNT(*) AS cnt FROM sovereign_benchmark_runs WHERE state IN ({placeholders})",
                _ACTIVE_STATES,
            ).fetchone()
        return int(row["cnt"]) if row else 0

    def count_runs(self) -> int:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            row = conn.execute("SELECT COUNT(*) AS cnt FROM sovereign_benchmark_runs").fetchone()
        return int(row["cnt"]) if row else 0

    def save_results(
        self,
        benchmark_run_id: str,
        results: list[BenchmarkResultRecord],
    ) -> list[BenchmarkResultRecord]:
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                "DELETE FROM sovereign_benchmark_results WHERE benchmark_run_id=?",
                (benchmark_run_id,),
            )
            for r in results:
                conn.execute(
                    """
                    INSERT INTO sovereign_benchmark_results (
                        benchmark_result_id, benchmark_run_id, metric_name,
                        metric_value, metric_unit, confidence, sample_count,
                        minimum_value, maximum_value, mean_value, median_value,
                        standard_deviation, warning_codes_json, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        r.benchmark_result_id,
                        benchmark_run_id,
                        r.metric_name,
                        r.metric_value,
                        r.metric_unit,
                        r.confidence,
                        r.sample_count,
                        r.minimum_value,
                        r.maximum_value,
                        r.mean_value,
                        r.median_value,
                        r.standard_deviation,
                        json.dumps(list(r.warning_codes)),
                        r.created_at,
                    ),
                )
        return self.list_results(benchmark_run_id)

    def list_results(self, benchmark_run_id: str) -> list[BenchmarkResultRecord]:
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            rows = conn.execute(
                "SELECT * FROM sovereign_benchmark_results WHERE benchmark_run_id=? ORDER BY rowid ASC",
                (benchmark_run_id,),
            ).fetchall()
        return [_row_to_result(r) for r in rows]

    def save_calibration(self, calibration: ResourceCalibrationRecord) -> ResourceCalibrationRecord:
        with write_transaction(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            conn.execute(
                """
                INSERT INTO sovereign_resource_calibrations (
                    calibration_id, model_profile_id, profile_revision,
                    benchmark_run_id, estimate_version,
                    predicted_peak_memory_bytes, observed_peak_memory_bytes,
                    calibrated_minimum_bytes, calibrated_recommended_bytes,
                    calibration_ratio, confidence, sample_count, created_at, expires_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    calibration.calibration_id,
                    calibration.model_profile_id,
                    calibration.profile_revision,
                    calibration.benchmark_run_id,
                    calibration.estimate_version,
                    calibration.predicted_peak_memory_bytes,
                    calibration.observed_peak_memory_bytes,
                    calibration.calibrated_minimum_bytes,
                    calibration.calibrated_recommended_bytes,
                    calibration.calibration_ratio,
                    calibration.confidence,
                    calibration.sample_count,
                    calibration.created_at,
                    calibration.expires_at,
                ),
            )
            # Keep at most MAX_CALIBRATIONS_PER_PROFILE (5) per profile
            rows = conn.execute(
                """
                SELECT calibration_id FROM sovereign_resource_calibrations
                WHERE model_profile_id=?
                ORDER BY created_at DESC, rowid DESC
                """,
                (calibration.model_profile_id,),
            ).fetchall()
            if len(rows) > MAX_CALIBRATIONS_PER_PROFILE:
                to_delete = [r["calibration_id"] for r in rows[MAX_CALIBRATIONS_PER_PROFILE:]]
                placeholders = ",".join("?" for _ in to_delete)
                conn.execute(
                    f"DELETE FROM sovereign_resource_calibrations WHERE calibration_id IN ({placeholders})",
                    tuple(to_delete),
                )
        return calibration

    def list_calibrations(
        self,
        model_profile_id: str,
        limit: int = MAX_CALIBRATIONS_PER_PROFILE,
    ) -> list[ResourceCalibrationRecord]:
        bounded_limit = max(1, min(int(limit), MAX_CALIBRATIONS_PER_PROFILE))
        with open_connection(self._db_path, busy_timeout_ms=self._busy_timeout_ms) as conn:
            rows = conn.execute(
                """
                SELECT * FROM sovereign_resource_calibrations
                WHERE model_profile_id=?
                ORDER BY created_at DESC, rowid DESC
                LIMIT ?
                """,
                (model_profile_id, bounded_limit),
            ).fetchall()
        return [_row_to_calibration(r) for r in rows]

    def get_latest_calibration(self, model_profile_id: str) -> Optional[ResourceCalibrationRecord]:
        items = self.list_calibrations(model_profile_id, limit=1)
        return items[0] if items else None
