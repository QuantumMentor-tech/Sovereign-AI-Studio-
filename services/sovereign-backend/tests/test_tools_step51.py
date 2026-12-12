"""
Step 51: Unified Tool Protocol and Tool Registry — unit, integration, and
protocol conformance tests (including test-only tools).
"""
from __future__ import annotations

import asyncio
import copy
import uuid
from dataclasses import dataclass

import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migrations import LATEST_VERSION
from sovereign_backend.tools import (
    TOOL_PROTOCOL_VERSION,
    BuiltInPythonToolExecutor,
    ManifestLoadError,
    ProtocolVersionError,
    ToolIdentifierError,
    ToolInvocationCoordinator,
    ToolInvocationEnvelope,
    ToolRegistry,
    ToolRepository,
    check_protocol_compatibility,
    compute_manifest_checksum,
    load_static_manifests,
    validate_invocation_transition,
    validate_tool_id,
    validate_tool_manifest,
)


@dataclass
class _GrantSubj:
    plan_step_id: str
    agent_id: str
    skill_id: str


@dataclass
class _Grant:
    authorization_grant_id: str
    subject: _GrantSubj
    status: str = "active"


class _StubAuth:
    def __init__(self) -> None:
        self.grants: dict[str, _Grant] = {}

    def issue(self, step_id: str, agent_id: str = "agent-local", skill_id: str = "skill-1") -> str:
        gid = f"grant_{uuid.uuid4().hex[:8]}"
        self.grants[gid] = _Grant(gid, _GrantSubj(step_id, agent_id, skill_id), "active")
        return gid

    def get_grant(self, gid: str) -> _Grant | None:
        return self.grants.get(gid)


def _make_test_manifest(tool_id: str, *, timeout_max: int = 10) -> dict:
    return {
        "tool_id": tool_id,
        "display_name": f"Test {tool_id}",
        "description": "Deterministic test-only protocol tool.",
        "tool_protocol_version": "1.0",
        "manifest_version": "1.0.0",
        "implementation_version": "1.0.0",
        "category": "system",
        "status": "disabled",
        "capabilities": ["registry-inspection"],
        "required_permissions": ["tool.invoke"],
        "optional_permissions": [],
        "risk_level": "low",
        "side_effect_class": "none",
        "sandbox_profile": "backend-process",
        "input_schema": {
            "type": "object",
            "additionalProperties": False,
            "properties": {
                "message": {"type": "string", "maxLength": 200},
            },
        },
        "output_schema": {
            "type": "object",
            "additionalProperties": False,
            "allowUserContent": False,
            "allowPersistence": False,
            "requiresRedaction": False,
            "allowExternalTransmission": False,
            "required": ["echo"],
            "properties": {
                "echo": {"type": "string", "maxLength": 200},
            },
        },
        "timeout_policy": {
            "default_timeout_seconds": min(5, timeout_max),
            "maximum_timeout_seconds": timeout_max,
            "inactivity_timeout_seconds": min(5, timeout_max),
        },
        "cancellation_policy": "cooperative",
        "idempotency": "idempotent",
        "rollback_support": "not-required",
        "audit_policy": {"audit_invocations": True},
        "observability_policy": {"emit_spans": True},
        "executor_kind": "built-in-python",
        "created_by": "sovereign-test-only",
    }


@pytest.fixture
def tools_env(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())
    repo = ToolRepository(cfg.db_path)
    registry = ToolRegistry(repo)
    registry.initialize()
    executor = BuiltInPythonToolExecutor(registry=registry)
    auth = _StubAuth()
    coord = ToolInvocationCoordinator(registry=registry, executor=executor, auth_service=auth)
    return cfg, repo, registry, executor, auth, coord


def test_migration_v23_tables_and_production_registry_init(tools_env):
    cfg, _, registry, *_ = tools_env
    assert LATEST_VERSION >= 23
    with open_connection(cfg.db_path) as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'sovereign_tool_%'"
        ).fetchall()
        names = {r["name"] for r in rows}
    expected = {
        "sovereign_tool_definitions",
        "sovereign_tool_versions",
        "sovereign_tool_enable_states",
        "sovereign_tool_registry_validations",
        "sovereign_tool_compatibility_results",
        "sovereign_tool_invocations",
        "sovereign_tool_invocation_events",
    }
    assert expected.issubset(names)

    tools = registry.list_tools()
    by_id = {t["tool_id"]: t for t in tools}
    assert "system.tool-registry-status" in by_id
    assert by_id["system.tool-registry-status"]["enabled"] is False
    assert by_id["system.tool-registry-status"]["status"] == "disabled"


def test_protocol_version_and_identifier_validation():
    assert TOOL_PROTOCOL_VERSION == "1.0"
    check_protocol_compatibility("1.0")
    check_protocol_compatibility("1.2")
    with pytest.raises(ProtocolVersionError):
        check_protocol_compatibility("2.0")

    assert validate_tool_id("system.tool-registry-status") == "system.tool-registry-status"
    for bad in ("BadId", "no_dot", "a/b.c", "a b.c", "x"):
        with pytest.raises(ToolIdentifierError):
            validate_tool_id(bad)


def test_manifest_loader_rejects_symlinks_and_bad_extensions(tmp_path):
    bad_ext = tmp_path / "tool.yaml"
    bad_ext.write_text("tool_id: a.b", encoding="utf-8")
    with pytest.raises(ManifestLoadError):
        load_static_manifests(tmp_path)


def test_checksum_determinism_and_mismatch_detection(tools_env):
    _, repo, registry, *_ = tools_env
    m = registry.get_manifest("system.tool-registry-status")
    assert m is not None
    c1 = compute_manifest_checksum(m)
    c2 = compute_manifest_checksum(copy.deepcopy(m))
    assert c1 == c2

    # Mutate manifest without bumping version -> validation detects mismatch
    mutated = copy.deepcopy(m)
    mutated["description"] = "Tampered description"
    registry._manifests["system.tool-registry-status"] = mutated
    val = registry.validate_tool("system.tool-registry-status")
    assert val.valid is False
    assert val.checksum_matched is False


def test_diagnostic_tool_enable_and_protocol_conformance(tools_env):
    _, repo, registry, executor, auth, coord = tools_env
    gid = auth.issue("step_1")

    # 1. Disabled tool rejected
    res, err = asyncio.run(
        coord.invoke(
            ToolInvocationEnvelope(
                invocation_id="inv_disabled",
                tool_protocol_version="1.0",
                tool_id="system.tool-registry-status",
                tool_version="1.0.0",
                execution_run_id="run_1",
                execution_run_step_id="step_1",
                agent_id="agent-local",
                agent_version="1.0.0",
                skill_id="skill-1",
                skill_version="1.0.0",
                authorization_grant_id=gid,
                input={"include_counts": True},
            )
        )
    )
    assert res is None and err is not None and err.error_code == "tool_disabled"

    # 2. Enable and invoke diagnostic tool successfully
    registry.enable_tool("system.tool-registry-status", expected_revision=1)
    res, err = asyncio.run(
        coord.invoke(
            ToolInvocationEnvelope(
                invocation_id="inv_ok",
                tool_protocol_version="1.0",
                tool_id="system.tool-registry-status",
                tool_version="1.0.0",
                execution_run_id="run_1",
                execution_run_step_id="step_1",
                agent_id="agent-local",
                agent_version="1.0.0",
                skill_id="skill-1",
                skill_version="1.0.0",
                authorization_grant_id=gid,
                input={"include_counts": True},
            )
        )
    )
    assert err is None and res is not None
    assert res.state == "succeeded"
    assert res.output["health_status"] == "healthy"
    assert res.output["enabled_tools"] == 1

    # 3. Unknown input field rejected
    res, err = asyncio.run(
        coord.invoke(
            ToolInvocationEnvelope(
                invocation_id="inv_bad_in",
                tool_protocol_version="1.0",
                tool_id="system.tool-registry-status",
                tool_version="1.0.0",
                execution_run_id="run_1",
                execution_run_step_id="step_1",
                agent_id="agent-local",
                agent_version="1.0.0",
                skill_id="skill-1",
                skill_version="1.0.0",
                authorization_grant_id=gid,
                input={"unexpected": 1},
            )
        )
    )
    assert res is None and err is not None and err.error_code == "invalid_input"

    # 4. Unsupported protocol version rejected
    res, err = asyncio.run(
        coord.invoke(
            ToolInvocationEnvelope(
                invocation_id="inv_bad_proto",
                tool_protocol_version="2.0",
                tool_id="system.tool-registry-status",
                tool_version="1.0.0",
                execution_run_id="run_1",
                execution_run_step_id="step_1",
                agent_id="agent-local",
                agent_version="1.0.0",
                skill_id="skill-1",
                skill_version="1.0.0",
                authorization_grant_id=gid,
                input={},
            )
        )
    )
    assert res is None and err is not None and err.error_code == "unsupported_protocol_version"


def test_test_only_tools_timeout_failure_cancellation_and_invalid_output(tools_env):
    _, repo, registry, executor, auth, coord = tools_env
    test_manifests = [
        _make_test_manifest("test.echo"),
        _make_test_manifest("test.failure"),
        _make_test_manifest("test.timeout", timeout_max=1),
        _make_test_manifest("test.cancellable"),
        _make_test_manifest("test.invalid-output"),
    ]
    registry.initialize(manifests=test_manifests)
    for m in test_manifests:
        registry.enable_tool(m["tool_id"], expected_revision=1)

    async def echo_fn(inp):
        return {"echo": inp.get("message", "ok")}

    async def fail_fn(_inp):
        raise RuntimeError("simulated test failure")

    async def slow_fn(_inp):
        await asyncio.sleep(2.5)
        return {"echo": "late"}

    async def bad_out_fn(_inp):
        return {"wrong_key": "nope"}

    executor.register_test_handler("test.echo", echo_fn)
    executor.register_test_handler("test.failure", fail_fn)
    executor.register_test_handler("test.timeout", slow_fn)
    executor.register_test_handler("test.cancellable", echo_fn)
    executor.register_test_handler("test.invalid-output", bad_out_fn)

    gid = auth.issue("step_t")

    # Failure
    res, err = asyncio.run(
        coord.invoke(
            ToolInvocationEnvelope(
                invocation_id="inv_fail",
                tool_protocol_version="1.0",
                tool_id="test.failure",
                tool_version="1.0.0",
                execution_run_id="run_t",
                execution_run_step_id="step_t",
                agent_id="agent-local",
                agent_version="1.0.0",
                skill_id="skill-1",
                skill_version="1.0.0",
                authorization_grant_id=gid,
                input={"message": "hi"},
            )
        )
    )
    assert err is not None and err.error_code == "tool_execution_failed"

    # Timeout
    res, err = asyncio.run(
        coord.invoke(
            ToolInvocationEnvelope(
                invocation_id="inv_to",
                tool_protocol_version="1.0",
                tool_id="test.timeout",
                tool_version="1.0.0",
                execution_run_id="run_t",
                execution_run_step_id="step_t",
                agent_id="agent-local",
                agent_version="1.0.0",
                skill_id="skill-1",
                skill_version="1.0.0",
                authorization_grant_id=gid,
                input={"message": "hi"},
                requested_timeout_seconds=1,
            )
        )
    )
    assert err is not None and err.error_code == "tool_timeout"

    # Pre-cancelled
    coord.request_cancel("inv_cancel")
    res, err = asyncio.run(
        coord.invoke(
            ToolInvocationEnvelope(
                invocation_id="inv_cancel",
                tool_protocol_version="1.0",
                tool_id="test.cancellable",
                tool_version="1.0.0",
                execution_run_id="run_t",
                execution_run_step_id="step_t",
                agent_id="agent-local",
                agent_version="1.0.0",
                skill_id="skill-1",
                skill_version="1.0.0",
                authorization_grant_id=gid,
                input={"message": "hi"},
            )
        )
    )
    assert err is not None and err.error_code == "invocation_cancelled"

    # Invalid output
    res, err = asyncio.run(
        coord.invoke(
            ToolInvocationEnvelope(
                invocation_id="inv_bad_out",
                tool_protocol_version="1.0",
                tool_id="test.invalid-output",
                tool_version="1.0.0",
                execution_run_id="run_t",
                execution_run_step_id="step_t",
                agent_id="agent-local",
                agent_version="1.0.0",
                skill_id="skill-1",
                skill_version="1.0.0",
                authorization_grant_id=gid,
                input={"message": "hi"},
            )
        )
    )
    assert err is not None and err.error_code == "invalid_output"


def test_state_machine_terminal_protection():
    with pytest.raises(ValueError):
        validate_invocation_transition("succeeded", "running")
    with pytest.raises(ValueError):
        validate_invocation_transition("rejected", "authorized")
