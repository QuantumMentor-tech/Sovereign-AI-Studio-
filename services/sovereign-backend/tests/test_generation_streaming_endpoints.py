"""Authenticated Step 36 streaming generation endpoint tests."""
from unittest.mock import Mock
from sovereign_backend.generation_streaming.models import GenerationSnapshot


def test_streaming_endpoints_require_auth(client):
    assert client.get("/api/v1/generations/events").status_code == 401
    assert client.get("/api/v1/generations/run-1").status_code == 401
    assert client.post("/api/v1/generation-sessions/s1/generate-stream", json={"content": "hi"}).status_code == 401
    assert client.post("/api/v1/generations/run-1/cancel").status_code == 401


def test_snapshot_start_and_cancel_endpoints(client, auth_header, monkeypatch):
    snap = GenerationSnapshot(
        generation_run_id="run-1",
        session_id="sess-1",
        state="queued",
        assembled_text="",
        latest_sequence=0,
        updated_at="2026-12-10T00:00:00Z",
    )
    coord = Mock()
    coord.start_stream.return_value = snap
    coord.get_snapshot.return_value = snap
    coord.cancel.return_value = snap.model_copy(update={"state": "cancelled", "finish_reason": "cancelled"})
    monkeypatch.setattr("sovereign_backend.api.routes.generation_streaming._get_coordinator", lambda _r: coord)

    r1 = client.post("/api/v1/generation-sessions/sess-1/generate-stream", json={"content": "hello"}, headers=auth_header)
    assert r1.status_code == 200
    assert r1.json()["state"] == "queued"

    r2 = client.get("/api/v1/generations/run-1", headers=auth_header)
    assert r2.status_code == 200
    assert r2.json()["generation_run_id"] == "run-1"

    r3 = client.post("/api/v1/generations/run-1/cancel", headers=auth_header)
    assert r3.status_code == 200
    assert r3.json()["state"] == "cancelled"
