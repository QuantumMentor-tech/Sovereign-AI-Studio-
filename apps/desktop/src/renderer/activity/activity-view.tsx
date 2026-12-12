import React, { useEffect, useState } from "react";
import { useActivity } from "./activity-context.js";
import { TaskHistoryView } from "./task-history-view.js";
import { TaskTimeline } from "./task-timeline.js";
import { DecisionTraceView } from "./decision-trace-view.js";
import { PerformanceView } from "./performance-view.js";
import { SecurityAuditView } from "./security-audit-view.js";
import { RetentionDiagnosticsView } from "./retention-diagnostics-view.js";
import "../styles/activity.css";

type ActivityTab =
  | "history"
  | "decisions"
  | "performance"
  | "audit"
  | "retention";

export function ActivityView() {
  const {
    items,
    selectedTrace,
    events,
    decisions,
    transitions,
    performance,
    auditEvents,
    retentionPolicy,
    exports,
    loading,
    error,
    refreshHistory,
    selectTrace,
    refreshObservabilityPanels,
    runRetention,
    exportDiagnostics,
  } = useActivity();

  const [tab, setTab] = useState<ActivityTab>("history");
  const [statusFilter, setStatusFilter] = useState("");

  useEffect(() => {
    void refreshHistory(statusFilter ? { status: statusFilter } : undefined);
    void refreshObservabilityPanels();
  }, [refreshHistory, refreshObservabilityPanels, statusFilter]);

  return (
    <div className="act-root" data-testid="activity-view">
      <header className="act-header">
        <h2>Activity &amp; Decision Tracing</h2>
        <div className="act-filters">
          <label>
            Status
            <select
              className="act-input"
              value={statusFilter}
              onChange={(e) => setStatusFilter(e.target.value)}
            >
              <option value="">All</option>
              <option value="created">Created</option>
              <option value="running">Running</option>
              <option value="completed">Completed</option>
              <option value="failed">Failed</option>
            </select>
          </label>
        </div>
      </header>

      <nav className="act-tabs" aria-label="Activity Sections">
        <button type="button" className={`act-tab ${tab === "history" ? "is-active" : ""}`} onClick={() => setTab("history")}>
          Task History
        </button>
        <button type="button" className={`act-tab ${tab === "decisions" ? "is-active" : ""}`} onClick={() => setTab("decisions")}>
          Decision Traces
        </button>
        <button type="button" className={`act-tab ${tab === "performance" ? "is-active" : ""}`} onClick={() => setTab("performance")}>
          Performance
        </button>
        <button type="button" className={`act-tab ${tab === "audit" ? "is-active" : ""}`} onClick={() => setTab("audit")}>
          Security Audit
        </button>
        <button type="button" className={`act-tab ${tab === "retention" ? "is-active" : ""}`} onClick={() => setTab("retention")}>
          Retention and Diagnostics
        </button>
      </nav>

      {error && (
        <div className="act-error" role="alert">
          {error}
        </div>
      )}
      {loading && <p className="act-muted">Loading observability data...</p>}

      <div className="act-body">
        {tab === "history" && (
          <div className="act-split">
            <TaskHistoryView
              items={items}
              selectedTraceId={selectedTrace?.trace_id ?? null}
              onSelect={(id) => void selectTrace(id)}
            />
            <TaskTimeline events={events} transitions={transitions} />
          </div>
        )}
        {tab === "decisions" && <DecisionTraceView decisions={decisions} />}
        {tab === "performance" && <PerformanceView performance={performance} />}
        {tab === "audit" && <SecurityAuditView events={auditEvents} />}
        {tab === "retention" && (
          <RetentionDiagnosticsView
            policy={retentionPolicy}
            exports={exports}
            onRunRetention={() => void runRetention()}
            onExportDiagnostics={() => void exportDiagnostics()}
          />
        )}
      </div>
    </div>
  );
}
