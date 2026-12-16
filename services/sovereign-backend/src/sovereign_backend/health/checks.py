"""
Component health checks — Step 24.
Lightweight probes. No external network. No file scan. No process enumeration.
Target: under 250ms total.
"""
from __future__ import annotations
import time
from typing import Any
from fastapi import FastAPI
from sovereign_backend.health.models import (
    ComponentHealth, SafeHealthMetrics, HealthStatus,
)
from sovereign_backend.jobs.manager import MAX_QUEUE_SIZE
from sovereign_backend.jobs.worker_pool import WORKER_COUNT

__all__ = ["run_all_checks", "compute_overall_status"]

# Queue utilization thresholds
_QUEUE_DEGRADED_PCT = 70.0
_QUEUE_UNHEALTHY_PCT = 90.0

# Essential components whose unhealthy status makes overall health unhealthy
_ESSENTIAL = frozenset({
    "backend-service", "task-registry", "job-manager", "worker-pool",
})


def _check_backend_service(app: FastAPI) -> ComponentHealth:
    svc = getattr(app.state, "service_state", None)
    if svc is None or not svc.is_ready:
        return ComponentHealth(name="backend-service", status="unhealthy", message="Service not ready")
    return ComponentHealth(name="backend-service", status="healthy")


def _check_task_registry(app: FastAPI) -> ComponentHealth:
    mgr = getattr(app.state, "job_manager", None)
    if mgr is None:
        return ComponentHealth(name="task-registry", status="unhealthy", message="Job manager unavailable")
    try:
        catalog = mgr._registry.get_catalog()
        count = len(catalog)
        if count == 0:
            return ComponentHealth(name="task-registry", status="degraded", message="No tasks registered")
        return ComponentHealth(name="task-registry", status="healthy")
    except Exception:
        return ComponentHealth(name="task-registry", status="degraded", message="Registry probe failed")


def _check_job_manager(app: FastAPI) -> ComponentHealth:
    mgr = getattr(app.state, "job_manager", None)
    if mgr is None:
        return ComponentHealth(name="job-manager", status="unhealthy", message="Job manager unavailable")
    if mgr._shutting_down:
        return ComponentHealth(name="job-manager", status="unavailable", message="Shutting down")
    return ComponentHealth(name="job-manager", status="healthy")


def _check_worker_pool(app: FastAPI) -> ComponentHealth:
    wp = getattr(app.state, "worker_pool", None)
    if wp is None:
        return ComponentHealth(name="worker-pool", status="unhealthy", message="Worker pool unavailable")
    if not wp._started:
        return ComponentHealth(name="worker-pool", status="degraded", message="Workers not started")
    alive = sum(1 for t in wp._tasks if not t.done())
    if alive == 0:
        return ComponentHealth(name="worker-pool", status="unhealthy", message="No workers alive")
    if alive < WORKER_COUNT:
        return ComponentHealth(name="worker-pool", status="degraded",
                               message=f"{alive}/{WORKER_COUNT} workers alive")
    return ComponentHealth(name="worker-pool", status="healthy")


def _check_job_queue(app: FastAPI) -> tuple[ComponentHealth, int, int, float]:
    mgr = getattr(app.state, "job_manager", None)
    if mgr is None:
        return ComponentHealth(name="job-queue", status="unhealthy", message="Queue unavailable"), 0, 0, 0.0
    queued = mgr.queue.qsize()
    capacity = MAX_QUEUE_SIZE
    pct = (queued / capacity * 100.0) if capacity > 0 else 0.0
    if pct >= _QUEUE_UNHEALTHY_PCT:
        status: HealthStatus = "unhealthy"
        msg = f"Queue {pct:.0f}% full"
    elif pct >= _QUEUE_DEGRADED_PCT:
        status = "degraded"
        msg = f"Queue {pct:.0f}% full"
    else:
        status = "healthy"
        msg = None
    return ComponentHealth(name="job-queue", status=status, message=msg if status != "healthy" else None), queued, capacity, pct


def _check_event_broker(app: FastAPI) -> tuple[ComponentHealth, int, int, int]:
    broker = getattr(app.state, "event_broker", None)
    if broker is None:
        return ComponentHealth(name="event-broker", status="unhealthy", message="Event broker unavailable"), 0, 0, 0
    history_count = len(broker._history)
    history_cap = broker._history.maxlen or 1000
    subs = len(broker._subscribers)
    return ComponentHealth(name="event-broker", status="healthy"), history_count, history_cap, subs


def _check_event_streaming(app: FastAPI) -> ComponentHealth:
    broker = getattr(app.state, "event_broker", None)
    if broker is None:
        return ComponentHealth(name="event-streaming", status="unhealthy", message="Broker unavailable")
    if broker._heartbeat_task is not None and not broker._heartbeat_task.done():
        return ComponentHealth(name="event-streaming", status="healthy")
    return ComponentHealth(name="event-streaming", status="degraded", message="Heartbeat not running")


def _check_logging_emitter(_app: FastAPI) -> ComponentHealth:
    import logging
    root = logging.getLogger()
    if root.handlers:
        return ComponentHealth(name="logging-emitter", status="healthy")
    return ComponentHealth(name="logging-emitter", status="degraded", message="No handlers configured")


def _not_configured(name: str) -> ComponentHealth:
    return ComponentHealth(name=name, status="not-configured")


def _check_projects_repository(app: FastAPI) -> ComponentHealth:
    svc = getattr(app.state, "project_service", None)
    if svc is None:
        return ComponentHealth(name="projects-repository", status="not-configured")
    try:
        db_manager = getattr(app.state, "db_manager", None)
        if db_manager is None:
            return ComponentHealth(name="projects-repository", status="unavailable")
        from sovereign_backend.projects.repository import ProjectRepository
        repo = ProjectRepository(db_manager._config.db_path, busy_timeout_ms=db_manager._config.busy_timeout_ms)
        repo.count_active()  # Lightweight probe
        return ComponentHealth(name="projects-repository", status="healthy")
    except Exception:
        return ComponentHealth(name="projects-repository", status="degraded", message="Read probe failed")


def _check_workspaces_repository(app: FastAPI) -> ComponentHealth:
    svc = getattr(app.state, "workspace_service", None)
    if svc is None:
        return ComponentHealth(name="workspaces-repository", status="not-configured")
    try:
        db_manager = getattr(app.state, "db_manager", None)
        if db_manager is None:
            return ComponentHealth(name="workspaces-repository", status="unavailable")
        from sovereign_backend.workspaces.repository import WorkspaceRepository
        repo = WorkspaceRepository(db_manager._config.db_path, busy_timeout_ms=db_manager._config.busy_timeout_ms)
        repo.count_active()
        return ComponentHealth(name="workspaces-repository", status="healthy")
    except Exception:
        return ComponentHealth(name="workspaces-repository", status="degraded", message="Read probe failed")


def _check_workspace_selection(app: FastAPI) -> ComponentHealth:
    svc = getattr(app.state, "workspace_service", None)
    if svc is None:
        return ComponentHealth(name="workspace-selection", status="not-configured")
    try:
        db_manager = getattr(app.state, "db_manager", None)
        if db_manager is None:
            return ComponentHealth(name="workspace-selection", status="unavailable")
        from sovereign_backend.workspaces.repository import WorkspaceRepository
        repo = WorkspaceRepository(db_manager._config.db_path, busy_timeout_ms=db_manager._config.busy_timeout_ms)
        repo.get_selection()  # Ensures singleton exists
        return ComponentHealth(name="workspace-selection", status="healthy")
    except Exception:
        return ComponentHealth(name="workspace-selection", status="degraded", message="Selection probe failed")


def _get_database_health(app: FastAPI) -> ComponentHealth:
    db_manager = getattr(app.state, "db_manager", None)
    if db_manager is None:
        return ComponentHealth(name="database", status="not-configured")
    from sovereign_backend.database.health import get_database_component_health
    return get_database_component_health(db_manager)


def _check_hardware_detection(app: FastAPI) -> ComponentHealth:
    """Hardware detection service health — Step 31."""
    svc = getattr(app.state, "hardware_service", None)
    if svc is None:
        return ComponentHealth(name="hardware-detection", status="not-configured")
    try:
        cached, is_stale = svc._cache.get_or_stale()
        if cached is not None:
            if is_stale:
                return ComponentHealth(name="hardware-detection", status="degraded",
                                       message="Snapshot is stale")
            return ComponentHealth(name="hardware-detection", status="healthy")
        return ComponentHealth(name="hardware-detection", status="healthy")
    except Exception:
        return ComponentHealth(name="hardware-detection", status="degraded",
                               message="Hardware service probe failed")


def _check_runtime_coordinator(app: FastAPI) -> ComponentHealth:
    """Runtime coordinator health — Step 33."""
    coord = getattr(app.state, "runtime_coordinator", None)
    if coord is None:
        return ComponentHealth(name="runtime-coordinator", status="not-configured")
    try:
        status = coord.get_status()
        if status.state == "stopped":
            return ComponentHealth(name="runtime-coordinator", status="unavailable",
                                   message="Runtime coordinator stopped")
        return ComponentHealth(name="runtime-coordinator", status="healthy")
    except Exception:
        return ComponentHealth(name="runtime-coordinator", status="degraded",
                               message="Runtime coordinator probe failed")

def _check_user_profile(app: FastAPI) -> ComponentHealth:
    """Verify the profile singleton exists and is readable. No values exposed."""
    svc = getattr(app.state, "profile_service", None)
    if svc is None:
        return ComponentHealth(name="user-profile", status="not-configured")
    try:
        db_manager = getattr(app.state, "db_manager", None)
        if db_manager is None:
            return ComponentHealth(name="user-profile", status="unavailable")
        from sovereign_backend.profile.repository import ProfileRepository
        repo = ProfileRepository(db_manager._config.db_path, busy_timeout_ms=db_manager._config.busy_timeout_ms)
        record = repo.ensure_exists()
        if record is None or record.revision < 1:
            return ComponentHealth(name="user-profile", status="degraded", message="Invalid revision")
        return ComponentHealth(name="user-profile", status="healthy")
    except Exception:
        return ComponentHealth(name="user-profile", status="degraded", message="Read probe failed")


def _check_preferences(app: FastAPI) -> ComponentHealth:
    """Verify the preferences singleton exists and is readable. No values exposed."""
    svc = getattr(app.state, "preferences_service", None)
    if svc is None:
        return ComponentHealth(name="preferences", status="not-configured")
    try:
        db_manager = getattr(app.state, "db_manager", None)
        if db_manager is None:
            return ComponentHealth(name="preferences", status="unavailable")
        from sovereign_backend.preferences.repository import PreferencesRepository
        repo = PreferencesRepository(db_manager._config.db_path, busy_timeout_ms=db_manager._config.busy_timeout_ms)
        record = repo.ensure_exists()
        if record is None or record.revision < 1:
            return ComponentHealth(name="preferences", status="degraded", message="Invalid revision")
        return ComponentHealth(name="preferences", status="healthy")
    except Exception:
        return ComponentHealth(name="preferences", status="degraded", message="Read probe failed")


def _check_gemini_component(app: FastAPI, name: str) -> ComponentHealth:
    gw = getattr(app.state, "provider_gateway_service", None)
    if gw is None:
        return ComponentHealth(name=name, status="not-configured")
    rec = gw.get_provider("google-gemini")
    if rec is None or not rec.credential_configured:
        return ComponentHealth(name=name, status="not-configured")
    if rec.availability_state == "unavailable":
        return ComponentHealth(name=name, status="unavailable", message=rec.last_probe_error_code)
    if rec.availability_state in ("available", "unknown"):
        return ComponentHealth(name=name, status="healthy")
    return ComponentHealth(name=name, status="degraded", message=rec.availability_state)


def _check_step35_component(app: FastAPI, name: str, table: str | None = None) -> ComponentHealth:
    """Lightweight Step 35 component probe. Never exposes prompt or message content."""
    db_manager = getattr(app.state, "db_manager", None)
    if db_manager is None:
        return ComponentHealth(name=name, status="not-configured")
    if db_manager.status != "ready":
        return ComponentHealth(name=name, status="unavailable")
    if table is not None:
        try:
            from sovereign_backend.database.connection import open_connection
            with open_connection(db_manager._config.db_path, busy_timeout_ms=db_manager._config.busy_timeout_ms) as conn:
                conn.execute(f"SELECT 1 FROM {table} LIMIT 1").fetchone()
        except Exception:
            return ComponentHealth(name=name, status="degraded", message="Table probe failed")
    return ComponentHealth(name=name, status="healthy")


def compute_overall_status(components: list[ComponentHealth]) -> HealthStatus:
    """Compute overall health from component health list."""
    status_by_name = {c.name: c.status for c in components}
    # Any essential unhealthy → overall unhealthy
    for name in _ESSENTIAL:
        s = status_by_name.get(name)
        if s in ("unhealthy", "unavailable"):
            return "unhealthy"
    # Any component degraded → overall degraded
    for c in components:
        if c.status == "degraded":
            return "degraded"
    # Any essential unavailable → overall unavailable
    for name in _ESSENTIAL:
        if status_by_name.get(name) == "unavailable":
            return "unavailable"
    return "healthy"


def run_all_checks(app: FastAPI) -> tuple[list[ComponentHealth], SafeHealthMetrics]:
    """Run all component health checks. Returns (components, metrics)."""
    svc = getattr(app.state, "service_state", None)
    uptime = None
    if svc is not None and svc.startup_monotonic:
        uptime = round(time.monotonic() - svc.startup_monotonic, 1)

    mgr = getattr(app.state, "job_manager", None)
    wp = getattr(app.state, "worker_pool", None)

    # Run checks
    c_service = _check_backend_service(app)
    c_registry = _check_task_registry(app)
    c_manager = _check_job_manager(app)
    c_workers = _check_worker_pool(app)
    c_queue, queued, cap, q_pct = _check_job_queue(app)
    c_broker, hist_count, hist_cap, subs = _check_event_broker(app)
    c_streaming = _check_event_streaming(app)
    c_logging = _check_logging_emitter(app)

    # Not-configured future components (except database which is now active)
    not_configured = [
        _get_database_health(app),
        _check_user_profile(app),
        _check_preferences(app),
        _check_projects_repository(app),
        _check_workspaces_repository(app),
        _check_workspace_selection(app),
        _not_configured("models"),
        _check_step35_component(app, "providers", "sovereign_external_providers"),
        _not_configured("agents"),
        _not_configured("tools"),
        _not_configured("memory"),
        _check_hardware_detection(app),
        _check_runtime_coordinator(app),
        _check_step35_component(app, "prompt-template-repository", "sovereign_prompt_templates"),
        _check_step35_component(app, "generation-preset-repository", "sovereign_generation_presets"),
        _check_step35_component(app, "generation-session-repository", "sovereign_generation_sessions"),
        _check_step35_component(app, "context-planner"),
        _check_step35_component(app, "token-estimator"),
        _check_step35_component(app, "generation-stream-broker"),
        _check_step35_component(app, "generation-coordinator"),
        _check_step35_component(app, "generation-sse"),
        _check_step35_component(app, "runtime-streaming-adapters"),
        _check_step35_component(app, "benchmark-service", "sovereign_benchmark_runs"),
        _check_step35_component(app, "resource-observers"),
        _check_step35_component(app, "resource-calibration", "sovereign_resource_calibrations"),
        _check_step35_component(app, "openai-provider", "sovereign_external_providers"),
        _check_step35_component(app, "anthropic-provider", "sovereign_external_providers"),
        _check_gemini_component(app, "google-gemini-provider"),
        _check_gemini_component(app, "google-gemini-model-catalog"),
        _check_gemini_component(app, "google-gemini-streaming"),
        _check_step35_component(app, "deepseek-provider", "sovereign_external_providers"),
        _check_step35_component(app, "deepseek-model-catalog", "sovereign_external_providers"),
        _check_step35_component(app, "compatible-provider-registry", "sovereign_compatible_provider_endpoints"),
        _check_step35_component(app, "compatible-provider-network-policy"),
        _check_step35_component(app, "provider-credential-broker", "sovereign_provider_credential_metadata"),
        _check_step35_component(app, "provider-privacy-policy", "sovereign_provider_privacy_consents"),
        _check_step35_component(app, "provider-usage-ledger", "sovereign_provider_usage_events"),
        _check_step35_component(app, "provider-budget-policy", "sovereign_provider_budget_policies"),
        _check_step35_component(app, "provider-emergency-stop", "sovereign_external_gateway_state"),
        _check_step35_component(app, "intent-classifier", "sovereign_task_classifications"),
        _check_step35_component(app, "routing-policy-engine", "sovereign_routing_policy_evaluations"),
        _check_step35_component(app, "routing-candidate-evaluator", "sovereign_routing_candidates"),
        _check_step35_component(app, "planning-template-registry"),
        _check_step35_component(app, "planning-engine", "sovereign_execution_plans"),
        _check_step35_component(app, "dependency-validator", "sovereign_execution_plan_dependencies"),
        _check_step35_component(app, "plan-policy-validator", "sovereign_execution_plan_validations"),
        _check_step35_component(app, "agent-manifest-registry", "sovereign_agent_definitions"),
        _check_step35_component(app, "skill-manifest-registry", "sovereign_skill_definitions"),
        _check_step35_component(app, "agent-skill-compatibility", "sovereign_agent_skill_assignments"),
        _check_step35_component(app, "model-selection-engine", "sovereign_model_selection_decisions"),
        _check_step35_component(app, "selection-confidence-evaluator", "sovereign_model_selection_evidence"),
        _check_step35_component(app, "fallback-routing-engine", "sovereign_fallback_routes"),
        _check_step35_component(app, "permission-policy-registry", "sovereign_permission_policy_versions"),
        _check_step35_component(app, "approval-gate-engine", "sovereign_approval_requests"),
        _check_step35_component(app, "authorization-grant-service", "sovereign_authorization_grants"),
        _check_step35_component(app, "execution-coordinator", "sovereign_execution_runs"),
        _check_step35_component(app, "execution-state-machine", "sovereign_execution_run_steps"),
        _check_step35_component(app, "retry-engine", "sovereign_execution_retry_decisions"),
        _check_step35_component(app, "recovery-engine", "sovereign_execution_recovery_checkpoints"),
        _check_step35_component(app, "rollback-engine", "sovereign_execution_rollbacks"),
        _check_step35_component(app, "trace-recorder", "sovereign_trace_roots"),
        _check_step35_component(app, "decision-trace-service", "sovereign_decision_traces"),
        _check_step35_component(app, "state-transition-recorder", "sovereign_state_transitions"),
        _check_step35_component(app, "audit-recorder", "sovereign_security_audit_events"),
        _check_step35_component(app, "retention-service", "sovereign_retention_policies"),
        _check_step35_component(app, "diagnostic-export-service", "sovereign_diagnostic_exports"),
        _check_step35_component(app, "tool-manifest-registry", "sovereign_tool_definitions"),
        _check_step35_component(app, "tool-protocol-validator", "sovereign_tool_registry_validations"),
        _check_step35_component(app, "tool-compatibility-evaluator", "sovereign_tool_compatibility_results"),
        _check_step35_component(app, "tool-invocation-coordinator", "sovereign_tool_invocations"),
        _check_step35_component(app, "workspace-root-registry", "sovereign_workspace_roots"),
        _check_step35_component(app, "workspace-path-policy", "sovereign_workspace_tool_policy_versions"),
        _check_step35_component(app, "protected-file-policy", "sovereign_workspace_roots"),
        _check_step35_component(app, "workspace-tool-executor", "sovereign_workspace_change_proposals"),
        _check_step35_component(app, "workspace-change-journal", "sovereign_workspace_change_operations"),
        _check_step35_component(app, "workspace-rollback-service", "sovereign_workspace_rollback_operations"),
        _check_step35_component(app, "sandbox-backend-registry", "sovereign_sandbox_backends"),
        _check_step35_component(app, "command-profile-registry", "sovereign_command_proposals"),
        _check_step35_component(app, "terminal-process-supervisor", "sovereign_terminal_executions"),
        _check_step35_component(app, "terminal-output-stream", "sovereign_terminal_output_metadata"),
        _check_step35_component(app, "sandbox-cleanup-service", "sovereign_sandbox_cleanup_records"),
        _check_step35_component(app, "git-executable-adapter", "sovereign_git_policy_versions"),
        _check_step35_component(app, "git-repository-registry", "sovereign_git_repositories"),
        _check_step35_component(app, "git-configuration-policy", "sovereign_git_repository_validations"),
        _check_step35_component(app, "git-operation-locks", "sovereign_git_operation_locks"),
        _check_step35_component(app, "git-recovery-service", "sovereign_git_recovery_records"),
        _check_step35_component(app, "browser-network-guard", "sovereign_browser_policy_versions"),
        _check_step35_component(app, "browser-static-fetch", "sovereign_browser_sessions"),
        _check_step35_component(app, "browser-rendered-adapter", "sovereign_browser_sessions"),
        _check_step35_component(app, "browser-rate-limiter", "sovereign_origin_rate_limits"),
        _check_step35_component(app, "research-source-service", "sovereign_research_sources"),
        _check_step35_component(app, "citation-service", "sovereign_research_citations"),
        _check_step35_component(app, "productivity-format-registry", "sovereign_format_capabilities"),
        _check_step35_component(app, "document-adapter-registry", "sovereign_document_records"),
        _check_step35_component(app, "spreadsheet-adapter-registry", "sovereign_spreadsheet_records"),
        _check_step35_component(app, "email-adapter-registry", "sovereign_email_message_records"),
        _check_step35_component(app, "structured-data-adapter-registry", "sovereign_data_profiles"),
        _check_step35_component(app, "productivity-preview-service", "sovereign_document_records"),
        _check_step35_component(app, "productivity-transformation-service", "sovereign_productivity_transformations"),
        _check_step35_component(app, "extension-registry", "sovereign_extension_audit_events"),
        _check_step35_component(app, "mcp-server-registry", "sovereign_mcp_servers"),
        _check_step35_component(app, "mcp-session-manager", "sovereign_mcp_sessions"),
        _check_step35_component(app, "plugin-package-inspector", "sovereign_plugin_packages"),
        _check_step35_component(app, "plugin-signature-verifier", "sovereign_extension_publishers"),
        _check_step35_component(app, "extension-permission-evaluator", "sovereign_extension_permissions"),
        _check_step35_component(app, "plugin-runtime-coordinator", "sovereign_extension_runtime_sessions"),
        _check_step35_component(app, "extension-quarantine-service", "sovereign_extension_quarantine_records"),
        _check_step35_component(app, "session-memory-repository", "sovereign_session_memory_settings"),
        _check_step35_component(app, "session-memory-candidate-service", "sovereign_session_memory_candidates"),
        _check_step35_component(app, "session-summary-service", "sovereign_session_summaries"),
        _check_step35_component(app, "session-compaction-service", "sovereign_session_compactions"),
        _check_step35_component(app, "session-context-assembly", "sovereign_session_context_snapshots"),
        _check_step35_component(app, "session-memory-conflict-service", "sovereign_session_memory_conflicts"),
        _check_step35_component(app, "long-term-memory-repository", "sovereign_long_term_memory_settings"),
        _check_step35_component(app, "long-term-memory-promotion-service", "sovereign_long_term_memory_promotions"),
        _check_step35_component(app, "long-term-memory-selection-service", "sovereign_long_term_memory_use_records"),
        _check_step35_component(app, "long-term-memory-conflict-service", "sovereign_long_term_memory_conflicts"),
        _check_step35_component(app, "project-memory-repository", "sovereign_project_memory_settings"),
        _check_step35_component(app, "project-memory-decision-service", "sovereign_project_architecture_decisions"),
        _check_step35_component(app, "project-memory-staleness-service", "sovereign_project_memory_staleness_checks"),
        _check_step35_component(app, "project-memory-selection-service", "sovereign_project_memory_use_records"),
        _check_step35_component(app, "knowledge-collection-repository", "sovereign_knowledge_collections"),
        _check_step35_component(app, "knowledge-source-registry", "sovereign_knowledge_sources"),
        _check_step35_component(app, "knowledge-ingestion-coordinator", "sovereign_ingestion_jobs"),
        _check_step35_component(app, "knowledge-section-store", "sovereign_knowledge_sections"),
        _check_step35_component(app, "retrieval-chunking-service", "sovereign_retrieval_chunks"),
        _check_step35_component(app, "embedding-adapter-registry", "sovereign_embedding_models"),
        _check_step35_component(app, "embedding-model-validator", "sovereign_embedding_profiles"),
        _check_step35_component(app, "keyword-index-service", "sovereign_keyword_index_metadata"),
        _check_step35_component(app, "vector-index-service", "sovereign_embedding_vectors"),
        _check_step35_component(app, "hybrid-search-service", "sovereign_hybrid_search_profiles"),
        _check_step35_component(app, "retrieval-index-coordinator", "sovereign_retrieval_index_jobs"),
        _check_step35_component(app, "retrieval-benchmark-service", "sovereign_search_benchmarks"),
        _check_step35_component(app, "rag-policy-service", "sovereign_rag_settings"),
        _check_step35_component(app, "rag-query-service", "sovereign_rag_retrieval_requests"),
        _check_step35_component(app, "rag-retrieval-orchestrator", "sovereign_rag_runs"),
        _check_step35_component(app, "rag-evidence-service", "sovereign_rag_evidence_blocks"),
        _check_step35_component(app, "rag-injection-defense", "sovereign_rag_evidence_blocks"),
        _check_step35_component(app, "rag-context-packer", "sovereign_rag_context_blocks"),
        _check_step35_component(app, "rag-grounded-generation", "sovereign_rag_claims"),
        _check_step35_component(app, "rag-citation-validator", "sovereign_rag_validation_results"),
        _check_step35_component(app, "rag-transfer-preview", "sovereign_rag_transfer_previews"),
        _check_step35_component(app, "rag-recovery-service", "sovereign_rag_run_events"),
        _check_step35_component(app, "general-assistant-service", "sovereign_general_assistant_settings"),
        _check_step35_component(app, "general-assistant-policy", "sovereign_general_assistant_policy_versions"),
        _check_step35_component(app, "general-assistant-sessions", "sovereign_general_assistant_sessions"),
        _check_step35_component(app, "general-assistant-mode-decisions", "sovereign_general_assistant_mode_decisions"),
        _check_step35_component(app, "general-assistant-tool-proposals", "sovereign_general_assistant_tool_proposals"),
        _check_step35_component(app, "general-assistant-evaluations", "sovereign_general_assistant_evaluations"),
        _check_step35_component(app, "coding-agent-service", "sovereign_coding_agent_settings"),
        _check_step35_component(app, "coding-agent-tasks", "sovereign_coding_tasks"),
        _check_step35_component(app, "coding-agent-plans", "sovereign_coding_plans"),
        _check_step35_component(app, "coding-agent-changes", "sovereign_coding_change_items"),
        _check_step35_component(app, "coding-agent-tests", "sovereign_coding_test_runs"),
        _check_step35_component(app, "coding-agent-reviews", "sovereign_coding_reviews"),
        _check_step35_component(app, "writing-agent-service", "sovereign_writing_agent_settings"),
        _check_step35_component(app, "writing-agent-projects", "sovereign_writing_projects"),
        _check_step35_component(app, "writing-agent-outlines", "sovereign_writing_outlines"),
        _check_step35_component(app, "writing-agent-drafts", "sovereign_writing_drafts"),
        _check_step35_component(app, "writing-agent-reviews", "sovereign_writing_editorial_reviews"),
        _check_step35_component(app, "writing-agent-exports", "sovereign_writing_exports"),
        _check_step35_component(app, "business-agent-service", "sovereign_business_agent_settings"),
        _check_step35_component(app, "business-agent-email-drafts", "sovereign_business_email_drafts"),
        _check_step35_component(app, "business-agent-agendas", "sovereign_business_meeting_agendas"),
        _check_step35_component(app, "business-agent-notes", "sovereign_business_meeting_notes"),
        _check_step35_component(app, "business-agent-action-items", "sovereign_business_action_items"),
        _check_step35_component(app, "business-agent-documents", "sovereign_business_documents"),
        _check_step35_component(app, "research-agent-service", "sovereign_research_agent_settings"),
        _check_step35_component(app, "research-agent-projects", "sovereign_research_projects"),
        _check_step35_component(app, "research-agent-sources", "sovereign_research_agent_sources"),
        _check_step35_component(app, "research-agent-evidence", "sovereign_research_agent_evidence"),
        _check_step35_component(app, "research-agent-claims", "sovereign_research_claims"),
        _check_step35_component(app, "research-agent-reports", "sovereign_research_reports"),
        _check_step35_component(app, "marketing-agent-service", "sovereign_marketing_agent_settings"),
        _check_step35_component(app, "marketing-agent-brands", "sovereign_brand_profiles"),
        _check_step35_component(app, "marketing-agent-seo-audits", "sovereign_seo_audits"),
        _check_step35_component(app, "marketing-agent-campaigns", "sovereign_campaign_briefs"),
        _check_step35_component(app, "marketing-agent-experiments", "sovereign_experiment_plans"),
        _check_step35_component(app, "marketing-agent-evaluations", "sovereign_marketing_evaluations"),
        _check_step35_component(app, "evaluation-suites", "sovereign_evaluation_suites"),
        _check_step35_component(app, "evaluation-cases", "sovereign_evaluation_cases"),
        _check_step35_component(app, "evaluation-runs", "sovereign_evaluation_runs"),
        _check_step35_component(app, "evaluation-gates", "sovereign_evaluation_regression_gates"),
        _check_step35_component(app, "evaluation-findings", "sovereign_evaluation_findings"),
        _check_step35_component(app, "mvp-readiness", "sovereign_mvp_readiness_assessments"),
    ]

    components = [
        c_service, c_registry, c_manager, c_workers,
        c_queue, c_broker, c_streaming, c_logging,
        *not_configured,
    ]

    # Collect safe metrics
    running = 0
    retained = 0
    active_w = 0
    if mgr is not None:
        retained = mgr.store.size
    if wp is not None:
        active_w = sum(1 for t in wp._tasks if not t.done())

    import logging as _logging
    log_status = "healthy" if _logging.getLogger().handlers else "degraded"

    metrics = SafeHealthMetrics(
        uptime_seconds=uptime,
        worker_count=WORKER_COUNT,
        active_workers=active_w,
        queued_jobs=queued,
        running_jobs=running,
        queue_capacity=cap,
        queue_utilization_pct=round(q_pct, 1),
        retained_jobs=retained,
        event_history_count=hist_count,
        event_history_capacity=hist_cap,
        active_event_subscribers=subs,
        logging_emitter_status=log_status,
    )

    return components, metrics
