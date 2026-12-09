"""Focused model profile API endpoint tests — Step 34."""
from unittest.mock import Mock

from sovereign_backend.model_profiles.models import MemoryEstimate


def test_memory_estimate_requires_auth(client):
    response = client.get("/api/v1/models/model-1/memory-estimate")
    assert response.status_code == 401


def test_memory_estimate_uses_bounded_context(client, auth_header, monkeypatch):
    service = Mock()
    service.estimate_memory.return_value = MemoryEstimate(
        model_id="model-1",
        estimated_minimum_bytes=1024,
        estimated_recommended_bytes=2048,
        confidence="estimated",
        assumptions=["Advisory estimate."],
    )
    monkeypatch.setattr(
        "sovereign_backend.api.routes.model_profiles._get_svc",
        lambda _request: service,
    )

    response = client.get(
        "/api/v1/models/model-1/memory-estimate?context_size=4096",
        headers=auth_header,
    )

    assert response.status_code == 200
    assert response.json()["model_id"] == "model-1"
    service.estimate_memory.assert_called_once_with("model-1", 4096)


def test_memory_estimate_rejects_out_of_range_context(client, auth_header):
    response = client.get(
        "/api/v1/models/model-1/memory-estimate?context_size=1",
        headers=auth_header,
    )
    assert response.status_code == 422


def test_restore_missing_profile_returns_not_found(client, auth_header, monkeypatch):
    service = Mock()
    service.restore_profile.side_effect = ValueError("profile_not_found")
    monkeypatch.setattr(
        "sovereign_backend.api.routes.model_profiles._get_svc",
        lambda _request: service,
    )

    response = client.post(
        "/api/v1/model-profiles/missing/restore",
        headers=auth_header,
    )

    assert response.status_code == 404
    assert response.json()["error"] == "profile_not_found"


def test_variant_rejects_unsupported_quantization(client, auth_header, monkeypatch):
    service = Mock()
    service.update_variant.side_effect = ValueError("unsupported_quantization")
    monkeypatch.setattr(
        "sovereign_backend.api.routes.model_profiles._get_svc",
        lambda _request: service,
    )

    response = client.put(
        "/api/v1/models/model-1/variant",
        headers=auth_header,
        json={"quantization": "invalid"},
    )

    assert response.status_code == 422
    assert response.json()["error"] == "unsupported_quantization"


def test_update_missing_family_returns_not_found(client, auth_header, monkeypatch):
    service = Mock()
    service.get_family.return_value = None
    monkeypatch.setattr(
        "sovereign_backend.api.routes.model_profiles._get_svc",
        lambda _request: service,
    )

    response = client.patch(
        "/api/v1/model-families/missing",
        headers=auth_header,
        json={"name": "Updated"},
    )

    assert response.status_code == 404
    assert response.json()["error"] == "family_not_found"