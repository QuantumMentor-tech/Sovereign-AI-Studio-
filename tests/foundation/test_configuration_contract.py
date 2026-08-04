"""
Foundation Test: Configuration Contract
Verifies tracked configuration profiles have safe defaults and
the environment variable catalog is consistent.
"""
import json
import pathlib
import re

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
PROFILES_DIR = REPO_ROOT / "config" / "profiles"
ENV_CATALOG = REPO_ROOT / "config" / "environment-variables.json"
ENV_EXAMPLE = REPO_ROOT / ".env.example"


def load_profile(name):
    p = PROFILES_DIR / f"{name}.json"
    return json.loads(p.read_text(encoding="utf-8"))


def test_all_profiles_parse():
    for name in ["development", "test", "production"]:
        p = PROFILES_DIR / f"{name}.json"
        assert p.exists(), f"Profile missing: {name}.json"
        data = json.loads(p.read_text(encoding="utf-8"))
        assert isinstance(data, dict)


def test_local_only_true_all_profiles():
    for name in ["development", "test", "production"]:
        data = load_profile(name)
        assert data["runtime"]["local_only"] is True, (
            f"[{name}] local_only must be True"
        )


def test_network_disabled_all_profiles():
    for name in ["development", "test", "production"]:
        data = load_profile(name)
        assert data["runtime"]["network_enabled"] is False, (
            f"[{name}] network_enabled must be False"
        )


def test_telemetry_disabled_all_profiles():
    for name in ["development", "test", "production"]:
        data = load_profile(name)
        assert data["runtime"]["telemetry_enabled"] is False, (
            f"[{name}] telemetry_enabled must be False"
        )


def test_backend_host_loopback_all_profiles():
    for name in ["development", "test", "production"]:
        data = load_profile(name)
        assert data["backend"]["host"] == "127.0.0.1", (
            f"[{name}] backend.host must be 127.0.0.1"
        )


def test_backend_port_ephemeral_all_profiles():
    for name in ["development", "test", "production"]:
        data = load_profile(name)
        assert data["backend"]["port"] == 0, (
            f"[{name}] backend.port must be 0 (ephemeral)"
        )


def test_public_binding_false_all_profiles():
    for name in ["development", "test", "production"]:
        data = load_profile(name)
        assert data["backend"]["public_binding_allowed"] is False, (
            f"[{name}] backend.public_binding_allowed must be False"
        )


def test_sensitive_logging_false_all_profiles():
    for name in ["development", "test", "production"]:
        data = load_profile(name)
        assert data["logging"]["include_sensitive_content"] is False, (
            f"[{name}] logging.include_sensitive_content must be False"
        )


def test_auto_download_false_all_profiles():
    for name in ["development", "test", "production"]:
        data = load_profile(name)
        assert data["runtime"]["auto_download_models"] is False


def test_auto_migrate_false_all_profiles():
    for name in ["development", "test", "production"]:
        data = load_profile(name)
        assert data["runtime"]["auto_apply_migrations"] is False


def test_unsigned_plugins_false_all_profiles():
    for name in ["development", "test", "production"]:
        data = load_profile(name)
        assert data["features"]["unsigned_plugins_allowed"] is False


def test_test_profile_uses_test_doubles():
    data = load_profile("test")
    assert data["testing"]["use_test_doubles"] is True, (
        "test profile must have use_test_doubles: true"
    )


def test_production_debug_tracebacks_false():
    data = load_profile("production")
    assert data["logging"]["debug_tracebacks"] is False, (
        "production profile must have debug_tracebacks: false"
    )


def test_env_catalog_parses():
    assert ENV_CATALOG.exists(), "config/environment-variables.json must exist"
    data = json.loads(ENV_CATALOG.read_text(encoding="utf-8"))
    assert "variables" in data


def test_env_vars_use_sovereign_prefix():
    data = json.loads(ENV_CATALOG.read_text(encoding="utf-8"))
    for var in data["variables"]:
        assert var["name"].startswith("SOVEREIGN_"), (
            f"Variable '{var['name']}' must start with SOVEREIGN_"
        )


def test_no_provider_key_in_env_example():
    if not ENV_EXAMPLE.exists():
        return
    content = ENV_EXAMPLE.read_text(encoding="utf-8")
    forbidden_patterns = [
        r'OPENAI_API_KEY\s*=\s*\S+',
        r'ANTHROPIC_API_KEY\s*=\s*\S+',
        r'sk-[A-Za-z0-9]{20,}',
    ]
    for pat in forbidden_patterns:
        assert not re.search(pat, content), (
            f".env.example must not contain provider credentials (pattern: {pat})"
        )


def test_env_example_variables_in_catalog():
    if not ENV_EXAMPLE.exists():
        return
    catalog = json.loads(ENV_CATALOG.read_text(encoding="utf-8"))
    catalog_names = {v["name"] for v in catalog["variables"]}
    example_content = ENV_EXAMPLE.read_text(encoding="utf-8")
    for line in example_content.splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            var_name = line.split("=")[0].strip()
            if var_name.startswith("SOVEREIGN_"):
                assert var_name in catalog_names, (
                    f"Variable {var_name} in .env.example not in catalog"
                )
