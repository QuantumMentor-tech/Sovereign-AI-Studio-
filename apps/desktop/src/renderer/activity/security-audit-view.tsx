import React from "react";
import type { SecurityAuditEventRecord } from "../../shared/observability-contracts.js";

export function SecurityAuditView({ events }: { events: SecurityAuditEventRecord[] }) {
  return (
    <section className="act-audit" aria-label="Security Audit">
      <h3 className="act-section-title">Security Audit (Metadata Only)</h3>
      {events.length === 0 ? (
        <p className="act-muted">No security audit events recorded.</p>
      ) : (
        <table className="act-table">
          <thead>
            <tr>
              <th>Time</th>
              <th>Action</th>
              <th>Actor</th>
              <th>Entity</th>
              <th>Outcome</th>
              <th>Reason</th>
            </tr>
          </thead>
          <tbody>
            {events.map((ev) => (
              <tr key={ev.audit_event_id}>
                <td>{ev.occurred_at}</td>
                <td>{ev.action_kind}</td>
                <td>{ev.actor_kind}</td>
                <td>
                  {ev.entity_kind}:{ev.entity_id}
                </td>
                <td>{ev.outcome}</td>
                <td>{ev.safe_reason_code}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </section>
  );
}
