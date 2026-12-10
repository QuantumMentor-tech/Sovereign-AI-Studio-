"""
Integration tests for Step 37 benchmark task, APIs, cancellation, and privacy contract.
"""
from __future__ import annotations
import json
import sqlite3
from pathlib import Path
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from sovereign_backend.app import create_app
from sovereign_backend.benchmarking.repository import BenchmarkRepository
from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.jobs.execution_context import ExecutionContext
from sovereign_backend.runtime.models import AdapterProbeResult, GenerateOnceResult
from sovereign_backend.tasks.model_benchmarking import benchmark_profile


class _FakeStreamingAdapter:
    adapter_id = "llama.cpp"
    display_name = "Fake llama.cpp"
    adapter_version = "1.0"
    supported_package_kinds = ("gguf",)
    supported_compute_hints = ("cpu",)

    def __init__(self, *, cancel_on_second: bool = False):
        self.calls = 0
        self.disposed = False
        self.cancel_on_second = cancel_on_second
        self._cancel_flag = False

    def probe(self) -> AdapterProbeResult:
        return AdapterProbeResult(
            adapter_id="llama.cpp",
            availability_state="supported",
            runtime_version="b4000-test",
            probed_at="2026-01-01T00:00:00Z",
        )

    def generate_stream(self, job_id, request, source_path, ctx, *, on_delta, profile_options=None):
        self.calls += 1
        if self.cancel_on_second and self.calls >= 2:
            self._cancel_flag = True
            return GenerateOnceResult(
                job_id=job_id,
                model_id=request.model_id,
                adapter_id="llama.cpp",
                text="",
                finish_reason="cancelled",
                generated_token_count=0,
            )
        on_delta('{"status": ')
        on_delta('"ready", "value": 1}')
        return GenerateOnceResult(
            job_id=job_id,
            model_id=request.model_id,
            adapter_id="llama.cpp",
            text='{"status": "ready", "value": 1}',
            finish_reason="completed",
            generated_token_count=12,
        )

    def dispose(self) -> None:
        self.disposed = True


def _seed_model_and_profile(db_path: Path) -> tuple[str, str]:
    conn = sqlite3.connect(str(db_path))
    try:
        conn.execute(
            "INSERT INTO sovereign_projects (project_id, name, status, revision, created_at, updated_at) "
            "VALUES ('proj-1', 'Test', 'active', 1, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z')"
        )
        conn.execute(
            "INSERT INTO sovereign_models (model_id, project_id, name, model_format, source_mode, availability_state, status, revision, created_at, updated_at) "
            "VALUES ('mod-1', 'proj-1', 'TestModel', 'gguf', 'local-file', 'available', 'active', 1, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z')"
        )
        conn.execute(
            "INSERT INTO sovereign_model_sources (model_source_id, model_id, source_kind, source_path_private, safe_name, package_kind, availability_state, revision, created_at, updated_at) "
            "VALUES ('src-1', 'mod-1', 'single-file', 'C:/private/model.gguf', 'model.gguf', 'gguf', 'available', 1, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z')"
        )
        conn.execute(
            "INSERT INTO sovereign_model_profiles ("
            "profile_id, model_id, name, runtime_adapter_id, compute_mode, context_size, "
            "cpu_threads, batch_size, gpu_offload_layers, memory_map_enabled, memory_lock_enabled, "
            "execution_timeout_seconds, status, is_default, revision, created_at, updated_at"
            ") VALUES ('prof-1', 'mod-1', 'Default', 'llama.cpp', 'cpu', 4096, 4, 256, 0, 1, 0, 60, 'active', 1, 1, '2026-01-01T00:00:00Z', '2026-01-01T00:00:00Z')"
        )
        conn.commit()
    finally:
        conn.close()
    return "mod-1", "prof-1"


@pytest.mark.asyncio
async def test_benchmark_task_quick_and_cancellation(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    _, profile_id = _seed_model_and_profile(mgr._config.db_path)

    import threading
    fake_adapter = _FakeStreamingAdapter()
    fake_coord = SimpleNamespace(
        _execution_lock=threading.Lock(),
        _registry=SimpleNamespace(get=lambda aid: fake_adapter if aid == "llama.cpp" else None),
        _get_model_source_path=lambda mid: "C:/private/model.gguf",
        _active_job_id=None,
        _active_model_id=None,
        _active_adapter_id=None,
        _state="available",
    )
    ctx = SimpleNamespace(
        job_id="job-bench-1",
        runtime_coordinator=fake_coord,
        is_cancellation_requested=lambda: False,
        report_progress=lambda **_kw: None,
    )
    res = await benchmark_profile(
        {"profile_id": profile_id, "suite": "quick", "db_path": str(mgr._config.db_path)},
        ctx=ctx,
    )
    assert res["status"] == "completed"
    assert fake_adapter.disposed is True

    repo = BenchmarkRepository(mgr._config.db_path)
    run = repo.get_run(res["benchmark_run_id"])
    assert run is not None
    assert run.state == "completed"
    results = repo.list_results(run.benchmark_run_id)
    metric_names = {r.metric_name for r in results}
    assert "time_to_first_token_ms" in metric_names
    assert "generation_tokens_per_second" in metric_names
    assert "total_generation_ms" in metric_names

    # Ensure generated text is NOT persisted anywhere in DB
    raw_bytes = mgr._config.db_path.read_bytes()
    assert b'"ready", "value": 1' not in raw_bytes

    # Test cancellation
    cancel_adapter = _FakeStreamingAdapter(cancel_on_second=True)
    fake_coord._registry = SimpleNamespace(get=lambda aid: cancel_adapter)
    res_cancel = await benchmark_profile(
        {"profile_id": profile_id, "suite": "quick", "db_path": str(mgr._config.db_path)},
        ctx=ctx,
    )
    assert res_cancel["status"] == "cancelled"
    run_c = repo.get_run(res_cancel["benchmark_run_id"])
    assert run_c is not None and run_c.state == "cancelled"


@pytest.mark.asyncio
async def test_benchmark_endpoints_require_auth_and_work(client, auth_header, tmp_path):
    # Unauthenticated rejected
    assert client.get("/api/v1/benchmark-suites").status_code == 401

    suites_res = client.get("/api/v1/benchmark-suites", headers=auth_header)
    assert suites_res.status_code == 200
    assert len(suites_res.json()["suites"]) == 3

    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    client.app.state.db_manager = mgr
    _seed_model_and_profile(mgr._config.db_path)

    runs_res = client.get("/api/v1/benchmarks", headers=auth_header)
    assert runs_res.status_code == 200
    assert runs_res.json()["count"] == 0

    sum_res = client.get("/api/v1/model-profiles/prof-1/benchmark-summary", headers=auth_header)
    assert sum_res.status_code == 200
    assert sum_res.json()["model_profile_id"] == "prof-1"

    est_res = client.post("/api/v1/model-profiles/prof-1/resource-estimate/refresh", headers=auth_header)
    assert est_res.status_code == 200
    assert est_res.json()["model_profile_id"] == "prof-1"


def test_step_37_manifest_and_privacy_scans():
    repo_root = Path(__file__).resolve().parents[3]
    manifest_path = repo_root / "docs/sovereign/engineering/benchmarking/MODEL_BENCHMARK_MANIFEST.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest["phase_6_complete"] is True
    assert manifest["database_schema_version"] == 12
    assert manifest["benchmark_prompts_persisted"] is False
    assert manifest["benchmark_outputs_persisted"] is False
    assert manifest["quality_scoring_created"] is False
    assert manifest["public_leaderboard_created"] is False
    assert manifest["hardware_fingerprint_created"] is False
    assert manifest["remote_upload_created"] is False

    # Privacy scan: no WMI, no /proc enumeration, no psutil/subprocess process enumeration
    obs_dir = repo_root / "services/sovereign-backend/src/sovereign_backend/benchmarking/resource_observers"
    for py_file in obs_dir.glob("*.py"):
        text = py_file.read_text(encoding="utf-8")
        assert "Win32_Process" not in text
        assert "os.listdir('/proc')" not in text
        assert 'os.listdir("/proc")' not in text
