import React from "react";
import type {
  DiagnosticExportRecord,
  RetentionPolicyRecord,
} from "../../shared/observability-contracts.js";

export function RetentionDiagnosticsView({
  policy,
  exports,
  onRunRetention,
  onExportDiagnostics,
}: {
  policy: RetentionPolicyRecord | null;
  exports: DiagnosticExportRecord[];
  onRunRetention: () => void;
  onExportDiagnostics: () => void;
}) {
  return (
    <section className="act-retention" aria-label="Retention and Diagnostics">
      <h3 className="act-section-title">Retention and Sanitized Diagnostics</h3>
      <p className="act-warning" role="note">
        This package contains sanitized technical history, decision metadata, and health
        information. It excludes prompts, responses, credentials, local file paths, and model
        files. Review the destination before sharing it.
      </p>
      {policy && (
        <p className="act-meta">
          Task History: {policy.task_history_days}d · Security Audit: {policy.security_audit_days}d ·
          Performance Metrics: {policy.performance_metrics_days}d
        </p>
      )}
      <div className="act-actions">
        <button type="button" className="act-btn act-btn-primary" onClick={onExportDiagnostics}>
          Export Sanitized Diagnostics (.sovdiagnostic)
        </button>
        <button type="button" className="act-btn" onClick={onRunRetention}>
          Run Retention Pruning
        </button>
      </div>
      {exports.length > 0 && (
        <ul className="act-list">
          {exports.map((ex) => (
            <li key={ex.export_id} className="act-meta">
              {ex.export_id} · {ex.record_count} records · {ex.created_at}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
