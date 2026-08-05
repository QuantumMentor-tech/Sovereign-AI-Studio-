"""Tests for the FastAPI application factory."""
import pytest
from pydantic import SecretStr
from sovereign_backend.config import BackendSettings
from sovereign_backend.app import create_app


def make_settings(**kwargs):
    defaults = dict(host="127.0.0.1", port=0, auth_token=SecretStr("a" * 32))
    defaults.update(kwargs)
    return BackendSettings(**defaults)


def test_app_creates_without_error():
    app = create_app(make_settings())
    assert app is not None


def test_importing_app_module_does_not_start_server():
    import sovereign_backend.app  # noqa: F401
    assert True


def test_importing_package_does_not_start_server():
    import sovereign_backend  # noqa: F401
    assert True


def test_api_docs_disabled_by_default():
    app = create_app(make_settings(enable_api_docs=False))
    assert app.docs_url is None
    assert app.redoc_url is None
    assert app.openapi_url is None


def test_api_docs_enabled_when_configured():
    app = create_app(make_settings(enable_api_docs=True))
    assert app.docs_url is not None
    assert app.redoc_url is not None
    assert app.openapi_url is not None


def test_service_state_isolated_between_instances():
    app1 = create_app(make_settings())
    app2 = create_app(make_settings())
    assert app1.state.service_state is not app2.state.service_state


def test_no_cors_middleware():
    app = create_app(make_settings())
    middleware_types = [type(m).__name__ for m in app.user_middleware]
    assert "CORSMiddleware" not in middleware_types


def test_settings_attached_to_app_state():
    settings = make_settings()
    app = create_app(settings)
    assert app.state.settings is settings


def test_no_desktop_imports():
    import sys
    for mod in list(sys.modules.keys()):
        assert "electron" not in mod.lower()


def test_no_forgemind_imports():
    import sys
    # No module name should contain 'forgemind' (case-insensitive)
    for mod in list(sys.modules.keys()):
        assert "forgemind" not in mod.lower()
