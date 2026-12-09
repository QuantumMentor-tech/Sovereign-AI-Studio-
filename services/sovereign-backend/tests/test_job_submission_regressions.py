"""Regression tests for model discovery and profile-test job submission."""
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from sovereign_backend.api.routes import model_discovery, model_profiles


class _RecordingJobManager:
    def __init__(self) -> None:
        self.submissions: list[dict] = []

    def submit(self, **submission):
        json.dumps(submission["parameters"])
        self.submissions.append(submission)
        return {"job_id": "job-regression", "state": "queued"}


def _request(job_manager: _RecordingJobManager):
    db = SimpleNamespace(status="ready", _config=SimpleNamespace(db_path=Path("test.db")))
    state = SimpleNamespace(db_manager=db, job_manager=job_manager)
    return SimpleNamespace(app=SimpleNamespace(state=state), state=SimpleNamespace())


@pytest.mark.asyncio
async def test_profile_test_submits_serializable_job_parameters():
    manager = _RecordingJobManager()

    result = await model_profiles.test_profile_endpoint(_request(manager), "profile-1")

    assert result["job_id"] == "job-regression"
    assert manager.submissions[0]["parameters"] == {
        "profile_id": "profile-1",
        "db_path": "test.db",
    }


@pytest.mark.asyncio
async def test_discovery_uses_job_manager_submit(monkeypatch):
    manager = _RecordingJobManager()
    repository = SimpleNamespace(
        create_run=lambda **_kwargs: "run-12345678",
        update_run_status=lambda *_args, **_kwargs: None,
    )
    monkeypatch.setattr(model_discovery, "_get_repo", lambda _request: repository)

    result = await model_discovery.start_discovery(
        _request(manager),
        model_discovery.DiscoveryStartBody(
            project_id="project-1",
            source_path="models",
        ),
    )

    assert result.job_id == "job-regression"
    assert manager.submissions[0]["task_type"] == "models.discover-local"