"""
Step 53: Sandboxed Terminal Execution — unit, adversarial, chaos, snapshot,
ANSI sanitization, change-import, cleanup, and recovery tests.
"""
from __future__ import annotations

import asyncio
import json
from pathlib import Path

import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migrations import LATEST_VERSION
from sovereign_backend.terminal_tools import (
    ArgumentValidationError,
    ExecutableDiscoveryError,
    ResourceLimits,
    SandboxBackendRecord,
    SandboxUnavailableError,
    TerminalToolsService,
    build_sanitized_environment,
    create_ephemeral_workspace_snapshot,
    normalize_and_bound_output,
    resolve_approved_executable,
    sanitize_terminal_text,
    select_sandbox_backend,
    validate_and_build_argv,
)
from sovereign_backend.terminal_tools.backends.base import SandboxRunResult
from sovereign_backend.terminal_tools.models import utc_now_iso
from sovereign_backend.workspace_tools import WorkspaceToolsService


class _FakeVerifiedBackend:
    """Test-only verified-isolated backend that executes inside snapshot_dir without touching host workspace."""

    def __init__(self, *, mode: str = "success") -> None:
        self._mode = mode

    def probe(self) -> SandboxBackendRecord:
        return SandboxBackendRecord(
            backend_id="sandbox-test-fake",
            backend_type="test-fake",
            security_level="verified-isolated",
            version="1.0.0",
            platform="test",
            filesystem_isolation=True,
            network_isolation=True,
            process_isolation=True,
            resource_limits=True,
            workspace_snapshot_support=True,
            change_detection_support=True,
            availability_state="available",
            safe_warnings_json="[]",
            last_probe_at=utc_now_iso(),
        )

    async def execute(self, *, executable_path, argv, working_dir: Path, env, limits, sandbox_mode):
        if self._mode == "timeout":
            return SandboxRunResult(
                exit_code=-1,
                stdout_bytes=b"",
                stderr_bytes=b"Timed out",
                timed_out=True,
                failure_code="execution_timed_out",
            )
        if self._mode == "write":
            (working_dir / "generated.txt").write_text("sandbox output\n", encoding="utf-8")
            return SandboxRunResult(
                exit_code=0,
                stdout_bytes=b"1 passed\x1b]0;EvilTitle\x07\n",
                stderr_bytes=b"",
                duration_ms=12,
            )
        return SandboxRunResult(
            exit_code=0,
            stdout_bytes=b"Python 3.14.0\n",
            stderr_bytes=b"",
            duration_ms=5,
        )


@pytest.fixture
def term_env(tmp_path):
    data_dir = tmp_path / "app_data"
    data_dir.mkdir()
    cfg = DatabaseConfig(data_dir=data_dir)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())

    ws_dir = tmp_path / "proj"
    ws_dir.mkdir()
    (ws_dir / "README.md").write_text("# Demo\n", encoding="utf-8")
    (ws_dir / ".env").write_text("SECRET=123\n", encoding="utf-8")
    (ws_dir / ".git").mkdir()
    (ws_dir / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")

    ws_svc = WorkspaceToolsService(cfg.db_path, sovereign_data_dir=data_dir)
    root = ws_svc.roots.register_root(project_id="p1", workspace_id="w1", safe_name="proj", raw_path=str(ws_dir))
    term_svc = TerminalToolsService(cfg.db_path, workspace_tools_service=ws_svc)
    return cfg, ws_dir, ws_svc, root, term_svc


def test_migration_v25_tables_exist(term_env):
    cfg, *_ = term_env
    assert LATEST_VERSION >= 25
    with open_connection(cfg.db_path) as conn:
        rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        names = {r["name"] for r in rows}
    expected = {
        "sovereign_sandbox_backends",
        "sovereign_command_profiles",
        "sovereign_command_profile_versions",
        "sovereign_command_proposals",
        "sovereign_terminal_executions",
        "sovereign_terminal_output_metadata",
        "sovereign_sandbox_snapshots",
        "sovereign_sandbox_change_sets",
        "sovereign_sandbox_cleanup_records",
    }
    assert expected.issubset(names)


def test_adversarial_argument_shell_metacharacters_and_shadowing(term_env):
    _, ws_dir, *_ = term_env

    # Shell metacharacters & blocked package commands rejected
    for bad in ("tests && rm -rf /", "tests; cat /etc/passwd", "$(whoami)", "`id`", "%PATH%"):
        with pytest.raises(ArgumentValidationError):
            validate_and_build_argv("terminal.python-pytest", {"test_target": bad})

    for bad_pm in ("install", "add", "dlx", "publish"):
        with pytest.raises(ArgumentValidationError):
            validate_and_build_argv("terminal.package-script", {"script_name": bad_pm})

    # Unapproved executable rejected
    with pytest.raises(ExecutableDiscoveryError):
        resolve_approved_executable("bash", workspace_root_path=ws_dir)
    with pytest.raises(ExecutableDiscoveryError):
        resolve_approved_executable("./python", workspace_root_path=ws_dir)


def test_environment_sanitization_and_workspace_snapshot_exclusions(term_env, tmp_path):
    _, ws_dir, *_ = term_env
    env = build_sanitized_environment(sandbox_home=tmp_path / "sb_home")
    assert "OPENAI_API_KEY" not in env
    assert "ANTHROPIC_API_KEY" not in env
    assert env["CI"] == "true"
    assert env["TERM"] == "dumb"

    snap = create_ephemeral_workspace_snapshot(workspace_root=ws_dir, snapshot_dir=tmp_path / "snap")
    assert "README.md" in snap.manifest
    assert ".env" not in snap.manifest
    assert ".git/HEAD" not in snap.manifest


def test_restricted_host_cannot_run_project_code(term_env):
    _, _, _, root, term_svc = term_env
    # Default Windows/macOS/Linux without Docker/bwrap only has restricted-host-process
    restricted_only = [
        SandboxBackendRecord(
            backend_id="sandbox-win",
            backend_type="windows-restricted-process",
            security_level="restricted-host-process",
            version="1.0.0",
            platform="windows",
            filesystem_isolation=False,
            network_isolation=False,
            process_isolation=True,
            resource_limits=True,
            workspace_snapshot_support=True,
            change_detection_support=True,
            availability_state="available",
            safe_warnings_json="[]",
            last_probe_at=utc_now_iso(),
        )
    ]
    with pytest.raises(SandboxUnavailableError):
        select_sandbox_backend(restricted_only, required_security_level="verified-isolated")


def test_verified_isolated_execution_ansi_sanitization_cleanup_and_change_import(term_env):
    _, ws_dir, ws_svc, root, term_svc = term_env
    fake = _FakeVerifiedBackend(mode="write")
    term_svc.sandbox_registry.register_backend("sandbox-test-fake", fake)
    term_svc.sandbox_registry.repo.upsert_sandbox_backend(fake.probe())

    prop = term_svc.supervisor.create_proposal(
        workspace_root_id=root.workspace_root_id,
        command_profile_id="terminal.python-pytest",
        logical_arguments={"quiet": True},
        sandbox_mode="ephemeral-write",
    )
    approved = term_svc.supervisor.approve_proposal(prop.command_proposal_id, expected_revision=prop.revision)
    ex = asyncio.run(
        term_svc.supervisor.execute_approved_proposal(
            proposal_id=approved.command_proposal_id,
            authorization_grant_id="grant_term_1",
        )
    )
    assert ex.state == "completed"
    assert ex.exit_code == 0
    assert ex.cleanup_status == "completed"
    assert "EvilTitle" not in ex.stdout_text  # OSC stripped
    assert not (ws_dir / "generated.txt").exists()  # Host workspace untouched!

    # Detected sandbox changes can be imported as Step 52 proposals (awaiting-approval)
    imported = term_svc.propose_import_changes(ex.execution_id)
    assert len(imported) == 1
    assert imported[0]["operation_kind"] == "create-text"
    assert imported[0]["state"] == "awaiting-approval"
    assert not (ws_dir / "generated.txt").exists()


def test_chaos_timeout_and_startup_orphan_recovery(term_env):
    _, _, _, root, term_svc = term_env
    fake_to = _FakeVerifiedBackend(mode="timeout")
    term_svc.sandbox_registry.register_backend("sandbox-test-fake", fake_to)
    term_svc.sandbox_registry.repo.upsert_sandbox_backend(fake_to.probe())

    prop = term_svc.supervisor.create_proposal(
        workspace_root_id=root.workspace_root_id,
        command_profile_id="terminal.python-pytest",
        logical_arguments={"quiet": True},
    )
    approved = term_svc.supervisor.approve_proposal(prop.command_proposal_id, expected_revision=prop.revision)
    ex = asyncio.run(
        term_svc.supervisor.execute_approved_proposal(
            proposal_id=approved.command_proposal_id,
            authorization_grant_id="grant_term_to",
        )
    )
    assert ex.state == "timed-out"
    assert ex.cleanup_status == "completed"

    # Simulate active execution on restart
    ex.state = "running"
    term_svc.repo.update_execution(ex)
    recovered = term_svc.recover_on_startup()
    assert recovered == 1
    after = term_svc.repo.get_execution(ex.execution_id)
    assert after is not None and after.state == "interrupted"


def test_ansi_and_output_redaction():
    cleaned = sanitize_terminal_text("ok\x1b]0;title\x07\x1b[2Jdone")
    assert cleaned == "okdone"
    txt, _, _ = normalize_and_bound_output(b"key=sk-1234567890abcdefghijklmnop", stream="stdout")
    assert "sk-1234567890" not in txt
    assert "[REDACTED]" in txt
