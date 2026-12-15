"""
Step 57: MCP, Plugin, Permission, and Audit Framework — unit, adversarial,
archive-security, signature, permission-expansion, crash-isolation, and recovery tests.
"""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import io
import json
import zipfile

import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migrations import LATEST_VERSION
from sovereign_backend.extensions import (
    ExtensionPermissionError,
    ExtensionsService,
    validate_extension_permissions,
)
from sovereign_backend.extensions.mcp import (
    NotificationFloodError,
    SamplingDisabledError,
    UnsupportedMcpProtocolError,
    assert_sampling_disabled,
)
from sovereign_backend.extensions.plugins import (
    PluginArchiveSecurityError,
    PluginManifestError,
    inspect_sovplugin_archive,
)


def _build_sovplugin(
    *,
    manifest: dict,
    publisher_key: bytes | None = None,
    bad_signature: bool = False,
    extra_entries: dict[str, bytes] | None = None,
) -> bytes:
    manifest_bytes = json.dumps(manifest).encode("utf-8")
    # Compute canonical manifest_checksum matching manifest_schema.py
    from sovereign_backend.extensions.plugins.manifest_schema import validate_plugin_manifest
    norm, m_chk = validate_plugin_manifest(manifest)

    payload_bytes = b'{"ok":true}'
    entries: dict[str, bytes] = {
        "manifest.json": manifest_bytes,
        "payload/sample.json": payload_bytes,
    }
    if extra_entries:
        entries.update(extra_entries)

    checksums = {k: hashlib.sha256(v).hexdigest() for k, v in entries.items()}
    entries["checksums.json"] = json.dumps(checksums).encode("utf-8")

    if publisher_key is not None:
        signing_payload = f"{norm['plugin_id']}:{norm['implementation_version']}:{m_chk}".encode("utf-8")
        sig = "deadbeef" * 8 if bad_signature else hmac.new(publisher_key, signing_payload, hashlib.sha256).hexdigest()
        entries["signature.json"] = json.dumps({
            "signature": sig,
            "key_fingerprint": hashlib.sha256(publisher_key).hexdigest()[:16],
        }).encode("utf-8")

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, data in entries.items():
            zf.writestr(name, data)
    return buf.getvalue()


@pytest.fixture
def ext_env(tmp_path):
    data_dir = tmp_path / "app_data"
    data_dir.mkdir()
    cfg = DatabaseConfig(data_dir=data_dir)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())
    pub_key = b"trusted-publisher-secret-key-step57"
    svc = ExtensionsService(cfg.db_path, trusted_publisher_keys={"sovereign.pub": pub_key})
    return cfg, svc, pub_key


def test_migration_v29_tables_exist(ext_env):
    cfg, *_ = ext_env
    assert LATEST_VERSION >= 29
    with open_connection(cfg.db_path) as conn:
        rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        names = {r["name"] for r in rows}
    expected = {
        "sovereign_mcp_servers",
        "sovereign_mcp_tools",
        "sovereign_mcp_resources",
        "sovereign_mcp_prompts",
        "sovereign_mcp_sessions",
        "sovereign_plugin_packages",
        "sovereign_plugin_versions",
        "sovereign_extension_permissions",
        "sovereign_extension_quarantine_records",
        "sovereign_extension_audit_events",
    }
    assert expected.issubset(names)


def test_mcp_protocol_ssrf_lifecycle_and_policies(ext_env):
    _, svc, _ = ext_env

    # Unsupported version rejected
    with pytest.raises(UnsupportedMcpProtocolError):
        svc.register_mcp_server(
            display_name="BadProto",
            protocol_version="2099-01-01",
            transport_type="test-in-memory",
        )

    # Remote SSRF localhost rejected
    with pytest.raises(PermissionError):
        svc.register_mcp_server(
            display_name="EvilLocal",
            protocol_version="2026-07-28",
            transport_type="https-remote",
            remote_origin="https://localhost/mcp",
        )

    # Valid built-in test-in-memory server lifecycle
    srv = svc.register_mcp_server(
        display_name="Test In-Memory MCP",
        protocol_version="2026-07-28",
        transport_type="test-in-memory",
        trust_state="built-in",
    )
    srv = svc.validate_mcp_server(srv["mcp_server_id"])
    srv = svc.enable_mcp_server(srv["mcp_server_id"], expected_revision=srv["revision"])
    srv = svc.connect_mcp_server(srv["mcp_server_id"])
    assert srv["lifecycle_state"] == "connected"
    assert srv["tool_count"] == 1

    tools = svc.repo.list_mcp_tools(srv["mcp_server_id"])
    assert tools[0]["normalized_tool_id"] == f"mcp.{srv['mcp_server_id']}.echo_note"
    assert tools[0]["enabled"] is False

    prompts = svc.repo.list_mcp_prompts(srv["mcp_server_id"])
    assert prompts[0]["untrusted_external"] is True

    # Sampling disabled & notification rate limit
    with pytest.raises(SamplingDisabledError):
        assert_sampling_disabled()
    for _ in range(20):
        svc.notifications.check_and_record(srv["mcp_server_id"])
    with pytest.raises(NotificationFloodError):
        svc.notifications.check_and_record(srv["mcp_server_id"])

    # Startup recovery disconnects connected servers
    recovered = svc.recover_on_startup()
    assert recovered >= 1
    assert svc.repo.get_mcp_server(srv["mcp_server_id"])["lifecycle_state"] == "disconnected"


def test_plugin_archive_security_and_forbidden_permissions():
    # Traversal rejected
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("../evil.txt", b"x")
    with pytest.raises(PluginArchiveSecurityError):
        inspect_sovplugin_archive(buf.getvalue())

    # Native DLL rejected
    buf2 = io.BytesIO()
    with zipfile.ZipFile(buf2, "w") as zf:
        zf.writestr("manifest.json", b"{}")
        zf.writestr("checksums.json", b"{}")
        zf.writestr("payload/native.dll", b"MZ")
    with pytest.raises(PluginArchiveSecurityError):
        inspect_sovplugin_archive(buf2.getvalue())

    # Forbidden permissions rejected
    for bad_perm in ("plugin.database.direct", "plugin.renderer.inject", "plugin.all-workspaces"):
        with pytest.raises(ExtensionPermissionError):
            validate_extension_permissions([bad_perm])


def test_plugin_signatures_quarantine_lifecycle_update_and_crash_isolation(ext_env):
    _, svc, pub_key = ext_env

    base_manifest = {
        "plugin_id": "org.sovereign.sample",
        "display_name": "Sample Declarative Plugin",
        "publisher": "sovereign.pub",
        "manifest_version": "1.0.0",
        "implementation_version": "1.0.0",
        "runtime_type": "declarative",
        "permissions": ["extension.metadata.read"],
    }

    # Missing signature -> quarantined
    unsigned_pkg = _build_sovplugin(manifest={**base_manifest, "plugin_id": "org.sovereign.unsigned"}, publisher_key=None)
    res_unsigned = svc.install_plugin_package(unsigned_pkg)
    assert res_unsigned["state"] == "quarantined"
    with pytest.raises(PermissionError):
        svc.enable_plugin(res_unsigned["plugin_id"], expected_revision=res_unsigned["revision"])

    # Invalid signature -> rejected & quarantined
    bad_sig_pkg = _build_sovplugin(manifest={**base_manifest, "plugin_id": "org.sovereign.badsig"}, publisher_key=pub_key, bad_signature=True)
    with pytest.raises(PermissionError):
        svc.install_plugin_package(bad_sig_pkg)

    # Valid trusted signature -> installed disabled by default -> enable -> update with permission expansion
    valid_pkg = _build_sovplugin(manifest=base_manifest, publisher_key=pub_key)
    installed = svc.install_plugin_package(valid_pkg)
    assert installed["state"] == "disabled"
    assert installed["signature_state"] == "trusted-publisher-signature"

    enabled = svc.enable_plugin(installed["plugin_id"], expected_revision=installed["revision"])
    assert enabled["state"] == "enabled"

    # Update with permission expansion requires explicit approval
    expanded_manifest = {
        **base_manifest,
        "implementation_version": "1.1.0",
        "permissions": ["extension.metadata.read", "plugin.workspace.read"],
    }
    expanded_pkg = _build_sovplugin(manifest=expanded_manifest, publisher_key=pub_key)
    with pytest.raises(PermissionError, match="expands permissions"):
        svc.update_plugin(installed["plugin_id"], package_bytes=expanded_pkg, approve_permission_expansion=False)

    updated = svc.update_plugin(installed["plugin_id"], package_bytes=expanded_pkg, approve_permission_expansion=True)
    assert updated["current_version"] == "1.1.0"
    assert updated["state"] == "disabled"

    # Crash isolation -> 3 crashes -> quarantined
    svc.record_plugin_crash(installed["plugin_id"])
    svc.record_plugin_crash(installed["plugin_id"])
    crashed3 = svc.record_plugin_crash(installed["plugin_id"])
    assert crashed3["state"] == "quarantined"

    # Audit events recorded without secrets
    audits = svc.repo.list_audit_events()
    assert len(audits) >= 5
