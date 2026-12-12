"""
Step 50: Task History, Observability, and Decision Tracing — unit, integration,
redaction, retention, diagnostic export, and Phase 8 reconstruction tests.
"""
from __future__ import annotations

import asyncio
import io
import json
import zipfile
from datetime import datetime, timedelta, timezone

import pytest

from sovereign_backend.database.config import DatabaseConfig
from sovereign_backend.database.connection import open_connection
from sovereign_backend.database.manager import DatabaseManager
from sovereign_backend.database.migrations import LATEST_VERSION
from sovereign_backend.observability import (
    EventValidationError,
    ObservabilityService,
    RedactionRejectedError,
    new_uuid4,
)


@pytest.fixture
def obs_env(tmp_path):
    cfg = DatabaseConfig(data_dir=tmp_path)
    mgr = DatabaseManager(cfg)
    asyncio.run(mgr.initialize())
    svc = ObservabilityService(cfg.db_path)
    return cfg, svc


def test_migration_v22_observability_tables_exist(obs_env):
    cfg, _ = obs_env
    assert LATEST_VERSION == 22
    with open_connection(cfg.db_path) as conn:
        rows = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()
        names = {r["name"] for r in rows}
    expected = {
        "sovereign_trace_roots",
        "sovereign_trace_spans",
        "sovereign_observability_events",
        "sovereign_decision_traces",
        "sovereign_decision_factors",
        "sovereign_state_transitions",
        "sovereign_local_performance_metrics",
        "sovereign_security_audit_events",
        "sovereign_retention_policies",
        "sovereign_retention_runs",
        "sovereign_diagnostic_exports",
    }
    assert expected.issubset(names)


def test_full_phase8_trace_reconstruction_and_monotonic_sequencing(obs_env):
    _, svc = obs_env
    root = svc.traces.create_trace_root(
        task_request_id="task_1",
        safe_title="Summarize local architecture",
        project_id="proj_1",
        workspace_id="ws_1",
        intent_category="summarization",
        route_type="local-first",
        status="completed",
    )
    corr = new_uuid4()
    span = svc.spans.start_span(
        trace_id=root.trace_id,
        span_kind="execution-run",
        entity_kind="execution_run",
        entity_id="execrun_1",
    )
    ev1 = svc.traces.record_event(
        trace_id=root.trace_id,
        correlation_id=corr,
        span_id=span.span_id,
        event_category="routing",
        event_type="route.selected",
        severity="info",
        safe_summary="Selected local-first route.",
        attributes={"intent_category": "summarization", "route_type": "local-first"},
    )
    ev2 = svc.traces.record_event(
        trace_id=root.trace_id,
        correlation_id=corr,
        span_id=span.span_id,
        causation_event_id=ev1.event_id,
        event_category="execution",
        event_type="execution.completed",
        severity="info",
        safe_summary="Execution completed successfully.",
        attributes={"execution_state": "completed", "duration_ms": 42},
    )
    svc.spans.finish_span(span.span_id, state="succeeded", duration_ms=42)

    svc.decisions.record_decision(
        trace_id=root.trace_id,
        decision_type="model-selection",
        decision_entity_id="sel_1",
        policy_versions={"selection": "1.0"},
        decision_result="local-q4",
        safe_summary="Selected local quantized model profile.",
        factors=[
            {
                "factor_category": "privacy",
                "safe_description": "Local-first policy satisfied",
                "result": "passed",
                "hard_constraint": True,
            }
        ],
    )

    svc.transitions.record_transition(
        trace_id=root.trace_id,
        entity_kind="execution_run",
        entity_id="execrun_1",
        from_state="queued",
        to_state="running",
        transition_reason_code="grant_consumed",
        actor_kind="backend",
    )
    svc.transitions.record_transition(
        trace_id=root.trace_id,
        entity_kind="execution_run",
        entity_id="execrun_1",
        from_state="running",
        to_state="completed",
        transition_reason_code="all_steps_succeeded",
        actor_kind="backend",
    )

    events = svc.repo.list_events(root.trace_id)
    assert [e.sequence_number for e in events] == [1, 2]
    assert events[1].causation_event_id == ev1.event_id
    assert len(svc.repo.list_spans(root.trace_id)) == 1
    assert len(svc.repo.list_decision_traces(root.trace_id)) == 1
    assert len(svc.repo.list_state_transitions(root.trace_id)) == 2


def test_redaction_and_allowlist_block_secrets_paths_and_prompts(obs_env):
    _, svc = obs_env
    root = svc.traces.create_trace_root(task_request_id="task_sec", safe_title="Security test")
    corr = new_uuid4()

    with pytest.raises(RedactionRejectedError):
        svc.traces.record_event(
            trace_id=root.trace_id,
            correlation_id=corr,
            event_category="execution",
            event_type="bad.secret",
            severity="error",
            safe_summary="Leaked sk-1234567890abcdefghijklmnop",
        )

    with pytest.raises(RedactionRejectedError):
        svc.traces.record_event(
            trace_id=root.trace_id,
            correlation_id=corr,
            event_category="execution",
            event_type="bad.path",
            severity="error",
            safe_summary="Path C:\\Users\\zamee\\secret.db",
        )

    with pytest.raises(RedactionRejectedError):
        svc.traces.record_event(
            trace_id=root.trace_id,
            correlation_id=corr,
            event_category="execution",
            event_type="bad.prompt",
            severity="info",
            safe_summary="Normal summary",
            attributes={"prompt_text": "Hello world"},
        )

    with pytest.raises(EventValidationError):
        svc.traces.record_event(
            trace_id=root.trace_id,
            correlation_id=corr,
            event_category="execution",
            event_type="bad.attr",
            severity="info",
            safe_summary="Normal summary",
            attributes={"unapproved_custom_key": "value"},
        )


def test_state_transition_integrity_rejects_stale_and_duplicate(obs_env):
    _, svc = obs_env
    root = svc.traces.create_trace_root(task_request_id="task_tr", safe_title="Transition test")
    svc.transitions.record_transition(
        trace_id=root.trace_id,
        entity_kind="plan",
        entity_id="plan_1",
        from_state="draft",
        to_state="approved",
        transition_reason_code="user_approved",
        actor_kind="user",
    )
    with pytest.raises(ValueError):
        svc.transitions.record_transition(
            trace_id=root.trace_id,
            entity_kind="plan",
            entity_id="plan_1",
            from_state="draft",
            to_state="approved",
            transition_reason_code="stale_replay",
            actor_kind="user",
        )


def test_retention_pruning_preserves_active_and_prunes_expired(obs_env):
    cfg, svc = obs_env
    old_root = svc.traces.create_trace_root(task_request_id="task_old", safe_title="Old completed", status="completed")
    active_root = svc.traces.create_trace_root(task_request_id="task_act", safe_title="Active running", status="running")

    old_iso = (datetime.now(timezone.utc) - timedelta(days=120)).isoformat()
    with open_connection(cfg.db_path) as conn:
        conn.execute("BEGIN")
        conn.execute(
            "UPDATE sovereign_trace_roots SET last_event_at = ? WHERE trace_id = ?",
            (old_iso, old_root.trace_id),
        )
        conn.execute("COMMIT")

    svc.retention.update_policy(
        task_history_days=30,
        security_audit_days=180,
        performance_metrics_days=30,
        completed_events_days=30,
        failed_events_days=180,
    )
    run = svc.retention.run_pruning()
    assert run.deleted_trace_count == 1
    assert run.preserved_active_count == 1
    assert svc.repo.get_trace_root(old_root.trace_id) is None
    assert svc.repo.get_trace_root(active_root.trace_id) is not None


def test_sanitized_diagnostic_export_and_performance_summary(obs_env):
    _, svc = obs_env
    root = svc.traces.create_trace_root(task_request_id="task_exp", safe_title="Exportable task", status="completed")
    svc.performance.record(metric_name="step_duration", metric_value=15.0, trace_id=root.trace_id)
    svc.performance.record(metric_name="step_duration", metric_value=25.0, trace_id=root.trace_id)
    summary = svc.performance.summarize(metric_name="step_duration")
    assert summary["metrics"]["step_duration"]["mean"] == 20.0

    rec, archive_bytes = svc.diagnostics.build_sanitized_package(limit=10)
    assert rec.file_extension == ".sovdiagnostic"
    with zipfile.ZipFile(io.BytesIO(archive_bytes), "r") as zf:
        names = set(zf.namelist())
        assert {
            "manifest.json",
            "task-history.json",
            "decision-traces.json",
            "state-transitions.json",
            "health-summary.json",
            "performance-summary.json",
            "environment-summary.json",
            "checksums.json",
        }.issubset(names)
        manifest = json.loads(zf.read("manifest.json").decode("utf-8"))
        assert "prompts" in manifest["excludes"]
