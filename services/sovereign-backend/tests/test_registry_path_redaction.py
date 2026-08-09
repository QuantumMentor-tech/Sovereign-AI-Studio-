"""Registry path redaction tests — Step 28. Source path never leaves backend."""
import pytest
from sovereign_backend.registry.models.models import ModelResponse
from sovereign_backend.registry.datasets.models import DatasetResponse
from sovereign_backend.registry.artifacts.models import ArtifactResponse


def test_model_response_has_no_source_path_field():
    fields = ModelResponse.model_fields
    assert "source_path" not in fields
    assert "absolute_path" not in fields
    assert "file_path" not in fields


def test_dataset_response_has_no_source_path_field():
    fields = DatasetResponse.model_fields
    assert "source_path" not in fields


def test_artifact_response_has_no_source_path_field():
    fields = ArtifactResponse.model_fields
    assert "source_path" not in fields


def test_model_response_has_source_name():
    """source_name (filename only) is permitted; source_path is not."""
    fields = ModelResponse.model_fields
    assert "source_name" in fields


def test_no_path_in_health_components(client, auth_header):
    resp = client.get("/api/v1/health/details", headers=auth_header)
    assert resp.status_code == 200
    text = resp.text
    assert "source_path" not in text
    assert ".gguf" not in text  # no file extension leaking through health


def test_no_path_in_runtime_metadata(client, auth_header):
    resp = client.get("/api/v1/meta/runtime", headers=auth_header)
    text = resp.text
    assert "source_path" not in text
    assert "absolute_path" not in text
