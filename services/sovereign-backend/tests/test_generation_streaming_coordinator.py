"""Streaming coordinator: completed persistence, cancellation, no partial persistence, privacy — Step 36."""
import asyncio
import logging
import time
import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.transactions import write_transaction
from sovereign_backend.generation_streaming.coordinator import StreamingGenerationCoordinator
from sovereign_backend.model_profiles.models import ProfileCreate
from sovereign_backend.model_profiles.service import ModelProfileService
from sovereign_backend.projects.models import ProjectCreateRequest
from sovereign_backend.projects.service import ProjectService
from sovereign_backend.runtime.adapter_registry import AdapterRegistry
from sovereign_backend.runtime.coordinator import RuntimeCoordinator
from sovereign_backend.runtime.models import GenerateOnceResult
from sovereign_backend.sessions.models import GenerationSessionCreate, SessionGenerateRequest
from sovereign_backend.sessions.repository import GenerationSessionRepository
from sovereign_backend.sessions.service import GenerationSessionService


class _FakeStreamingAdapter:
    adapter_id = "llama-cpp"
    display_name = "Fake Llama"
    adapter_version = "1.0"
    supported_package_kinds = ["gguf"]
    supported_compute_hints = ["cpu"]

    def __init__(self, deltas=None, delay_s=0.0):
        self._deltas = deltas or ["Hello", " ", "world!"]
        self._delay_s = delay_s

    def generate_stream(self, request, model_source_path, on_delta, cancellation_context=None, profile_options=None):
        assembled = []
        for d in self._deltas:
            if cancellation_context and cancellation_context.is_cancellation_requested():
                return GenerateOnceResult(
                    job_id="j", model_id=request.model_id, adapter_id="llama-cpp",
                    text="".join(assembled), finish_reason="cancelled",
                )
            if self._delay_s:
                time.sleep(self._delay_s)
            assembled.append(d)
            on_delta(d)
        return GenerateOnceResult(
            job_id="j", model_id=request.model_id, adapter_id="llama-cpp",
            text="".join(assembled), finish_reason="completed", generated_token_count=len(self._deltas),
        )


async def _setup_env(tmp_path, adapter):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    await mgr.initialize()
    proj, _ = await ProjectService(cfg.db_path, cfg.busy_timeout_ms).create_project(ProjectCreateRequest(name="Stream Proj"))
    model_id = "model-stream-1"
    model_file = tmp_path / "model.gguf"
    model_file.write_bytes(b"GGUF")
    with write_transaction(cfg.db_path, busy_timeout_ms=cfg.busy_timeout_ms) as conn:
        conn.execute(
            """
            INSERT INTO sovereign_models (
                model_id, project_id, name, model_format,
                status, availability_state, revision, created_at, updated_at
            ) VALUES (?, ?, 'Stream Model', 'gguf', 'active', 'available', 1, '2026-12-10T00:00:00Z', '2026-12-10T00:00:00Z')
            """,
            (model_id, proj.project_id),
        )
        conn.execute(
            """
            INSERT INTO sovereign_model_sources (
                model_source_id, model_id, source_kind, source_path_private,
                safe_name, package_kind, availability_state, revision, created_at, updated_at
            ) VALUES ('src-1', ?, 'single-file', ?, 'model.gguf', 'gguf', 'available', 1, '2026-12-10T00:00:00Z', '2026-12-10T00:00:00Z')
            """,
            (model_id, str(model_file)),
        )
    prof = ModelProfileService(cfg.db_path, cfg.busy_timeout_ms).create_profile(
        model_id, ProfileCreate(name="Stream Prof", runtime_adapter_id="llama-cpp", compute_mode="cpu")
    )
    sess = GenerationSessionService(cfg.db_path, cfg.busy_timeout_ms).create_session(
        GenerationSessionCreate(project_id=proj.project_id, model_id=model_id, model_profile_id=prof.profile_id)
    )
    reg = AdapterRegistry()
    reg.register(adapter)
    rt_coord = RuntimeCoordinator(db_path=cfg.db_path, busy_timeout_ms=cfg.busy_timeout_ms, registry=reg)
    stream_coord = StreamingGenerationCoordinator(
        db_path=cfg.db_path, busy_timeout_ms=cfg.busy_timeout_ms, runtime_coordinator=rt_coord,
    )
    return cfg, sess, stream_coord


@pytest.mark.asyncio
async def test_streaming_completes_and_persists_once_without_logging(tmp_path, caplog):
    cfg, sess, coord = await _setup_env(tmp_path, _FakeStreamingAdapter(["SECRET_D1_", "SECRET_D2"]))
    with caplog.at_level(logging.INFO):
        snap = coord.start_stream(
            session_id=sess.session_id,
            req=SessionGenerateRequest(content="SECRET_PROMPT"),
        )
        for _ in range(50):
            cur = coord.get_snapshot(snap.generation_run_id)
            if cur and cur.state == "completed":
                break
            await asyncio.sleep(0.02)

    cur = coord.get_snapshot(snap.generation_run_id)
    assert cur is not None and cur.state == "completed"
    assert cur.assembled_text == "SECRET_D1_SECRET_D2"

    msgs = GenerationSessionRepository(cfg.db_path, cfg.busy_timeout_ms).list_messages(sess.session_id)
    assert len(msgs) == 2
    assert msgs[1].role == "assistant"
    assert msgs[1].content == "SECRET_D1_SECRET_D2"

    log_blob = "\n".join(r.getMessage() for r in caplog.records)
    assert "SECRET_PROMPT" not in log_blob
    assert "SECRET_D1_" not in log_blob
    await coord.shutdown()


@pytest.mark.asyncio
async def test_active_cancellation_does_not_persist_partial_output(tmp_path):
    cfg, sess, coord = await _setup_env(tmp_path, _FakeStreamingAdapter(["Part1", "Part2", "Part3"], delay_s=0.05))
    snap = coord.start_stream(
        session_id=sess.session_id,
        req=SessionGenerateRequest(content="Cancel me"),
    )
    await asyncio.sleep(0.06)
    coord.cancel(snap.generation_run_id)
    for _ in range(50):
        cur = coord.get_snapshot(snap.generation_run_id)
        if cur and cur.state == "cancelled":
            break
        await asyncio.sleep(0.02)

    cur = coord.get_snapshot(snap.generation_run_id)
    assert cur is not None and cur.state == "cancelled"
    msgs = GenerationSessionRepository(cfg.db_path, cfg.busy_timeout_ms).list_messages(sess.session_id)
    assert len(msgs) == 1  # only user message; partial output not persisted
    assert msgs[0].role == "user"
    await coord.shutdown()
