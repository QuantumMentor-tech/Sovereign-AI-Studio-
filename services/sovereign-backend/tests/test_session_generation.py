"""One-shot session generation, failure policy, privacy, and restart persistence tests — Step 35."""
import asyncio
import logging
from types import SimpleNamespace
import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.transactions import write_transaction
from sovereign_backend.model_profiles.models import ProfileCreate
from sovereign_backend.model_profiles.service import ModelProfileService
from sovereign_backend.projects.models import ProjectCreateRequest
from sovereign_backend.projects.service import ProjectService
from sovereign_backend.sessions.generation_service import SessionGenerationService
from sovereign_backend.sessions.models import (
    GenerationSessionCreate,
    SessionGenerateRequest,
)
from sovereign_backend.sessions.repository import GenerationSessionRepository
from sovereign_backend.sessions.service import GenerationSessionService


def _seed_model_and_profile(db_path, busy_timeout_ms: int) -> tuple[str, str, str]:
    proj, _ = asyncio.run(ProjectService(db_path, busy_timeout_ms).create_project(ProjectCreateRequest(name="Gen Proj")))
    model_id = "model-local-1"
    with write_transaction(db_path, busy_timeout_ms=busy_timeout_ms) as conn:
        conn.execute(
            """
            INSERT INTO sovereign_models (
                model_id, project_id, name, model_format,
                status, availability_state, revision, created_at, updated_at
            ) VALUES (?, ?, 'Local Model', 'gguf', 'active', 'available', 1, '2026-12-09T00:00:00Z', '2026-12-09T00:00:00Z')
            """,
            (model_id, proj.project_id),
        )
    prof = ModelProfileService(db_path, busy_timeout_ms).create_profile(
        model_id,
        ProfileCreate(name="Default Profile", runtime_adapter_id="llama-cpp", compute_mode="cpu"),
    )
    return proj.project_id, model_id, prof.profile_id


class _FakeCoordinator:
    def __init__(self, status="completed", output_text="Local answer.", error_code=None, error_message=None):
        self._status = status
        self._output = output_text
        self._err_code = error_code
        self._err_msg = error_message

    def generate_once(self, _req, job_id=None, ctx=None):
        return SimpleNamespace(
            status=self._status,
            output_text=self._output,
            finish_reason="stop" if self._status == "completed" else None,
            output_token_count=4 if self._output else 0,
            duration_ms=25,
            error_code=self._err_code,
            error_message=self._err_msg,
        )


def test_one_shot_generation_persists_and_survives_restart(tmp_path, caplog):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())
    project_id, model_id, profile_id = _seed_model_and_profile(cfg.db_path, cfg.busy_timeout_ms)

    sess_svc = GenerationSessionService(cfg.db_path, cfg.busy_timeout_ms)
    sess = sess_svc.create_session(GenerationSessionCreate(
        project_id=project_id,
        model_id=model_id,
        model_profile_id=profile_id,
        title="Privacy Test Session",
        system_instruction="SECRET_SYSTEM_MARKER",
    ))

    gen_svc = SessionGenerationService(cfg.db_path, cfg.busy_timeout_ms)
    with caplog.at_level(logging.INFO):
        res = gen_svc.generate_response(
            session_id=sess.session_id,
            req=SessionGenerateRequest(content="SECRET_USER_PROMPT_TEXT"),
            coordinator=_FakeCoordinator(output_text="SECRET_ASSISTANT_REPLY_TEXT"),
        )

    assert res.user_message.content == "SECRET_USER_PROMPT_TEXT"
    assert res.assistant_message is not None
    assert res.assistant_message.content == "SECRET_ASSISTANT_REPLY_TEXT"
    assert res.generation_run.status == "succeeded"

    # Prompt and response contents must never appear in logs
    log_blob = "\n".join(r.getMessage() for r in caplog.records)
    assert "SECRET_USER_PROMPT_TEXT" not in log_blob
    assert "SECRET_ASSISTANT_REPLY_TEXT" not in log_blob
    assert "SECRET_SYSTEM_MARKER" not in log_blob

    # Restart persistence check via fresh service instance
    fresh_svc = GenerationSessionService(cfg.db_path, cfg.busy_timeout_ms)
    reloaded = fresh_svc.list_messages(sess.session_id)
    assert reloaded is not None and reloaded.total == 2


def test_failed_generation_keeps_user_message_and_no_partial_output(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())
    project_id, model_id, profile_id = _seed_model_and_profile(cfg.db_path, cfg.busy_timeout_ms)

    sess = GenerationSessionService(cfg.db_path, cfg.busy_timeout_ms).create_session(
        GenerationSessionCreate(project_id=project_id, model_id=model_id, model_profile_id=profile_id)
    )
    gen_svc = SessionGenerationService(cfg.db_path, cfg.busy_timeout_ms)

    with pytest.raises(RuntimeError):
        gen_svc.generate_response(
            session_id=sess.session_id,
            req=SessionGenerateRequest(content="Will fail safely"),
            coordinator=_FakeCoordinator(
                status="failed",
                output_text="PARTIAL_SHOULD_NOT_PERSIST",
                error_code="ADAPTER_ERR",
                error_message="Failed",
            ),
        )

    repo = GenerationSessionRepository(cfg.db_path, cfg.busy_timeout_ms)
    msgs = repo.list_messages(sess.session_id)
    assert len(msgs) == 1
    assert msgs[0].role == "user"
    assert msgs[0].content == "Will fail safely"
