"""Tests for the OpenAPI/documentation policy."""
import pytest
from starlette.testclient import TestClient
from pydantic import SecretStr
from sovereign_backend.config import BackendSettings
from sovereign_backend.app import create_app


def make_app(**kwargs):
    defaults = dict(host="127.0.0.1", port=0, auth_token=SecretStr("a" * 32))
    defaults.update(kwargs)
    settings = BackendSettings(**defaults)
    app = create_app(settings)
    app.state.service_state.mark_ready("127.0.0.1", 9999)
    return app


def get(app, path):
    with TestClient(app, base_url="http://127.0.0.1", headers={"Host": "127.0.0.1"}) as c:
        return c.get(path)


def test_swagger_disabled_by_default():
    assert get(make_app(enable_api_docs=False), "/docs").status_code == 404


def test_redoc_disabled_by_default():
    assert get(make_app(enable_api_docs=False), "/redoc").status_code == 404


def test_openapi_json_disabled_by_default():
    assert get(make_app(enable_api_docs=False), "/openapi.json").status_code == 404


def test_docs_can_be_enabled_explicitly():
    app = make_app(enable_api_docs=True)
    assert app.docs_url is not None
    assert app.openapi_url is not None


def test_default_app_has_docs_disabled():
    app = make_app(enable_api_docs=False)
    assert app.docs_url is None
    assert app.redoc_url is None
    assert app.openapi_url is None
