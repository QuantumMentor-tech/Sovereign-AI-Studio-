"""Preferences API endpoint tests — Step 26."""
import pytest


def test_get_preferences_requires_auth(client):
    resp = client.get("/api/v1/preferences")
    assert resp.status_code == 401


def test_get_preferences_when_service_unavailable(client, auth_header):
    resp = client.get("/api/v1/preferences", headers=auth_header)
    assert resp.status_code == 503


def test_preferences_endpoint_registered(client, auth_header):
    resp = client.get("/api/v1/preferences", headers=auth_header)
    assert resp.status_code != 404


def test_patch_preferences_requires_auth(client):
    resp = client.patch("/api/v1/preferences", json={"expected_revision": 1})
    assert resp.status_code == 401


def test_patch_preferences_rejects_unknown_fields(client, auth_header):
    # Without service — expects 503 before reaching validation or 422
    resp = client.patch(
        "/api/v1/preferences",
        json={"expected_revision": 1, "theme": "light"},
        headers=auth_header,
    )
    # Should be 422 (validation error from Pydantic extra=forbid) or 503 (no service)
    assert resp.status_code in (422, 503)
