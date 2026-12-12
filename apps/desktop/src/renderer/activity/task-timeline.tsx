import React from "react";
import type { ObservabilityEventRecord, StateTransitionRecord } from "../../shared/trace-contracts.js";

export function TaskTimeline({
  events,
  transitions,
}: {
  events: ObservabilityEventRecord[];
  transitions: StateTransitionRecord[];
}) {
  return (
    <section className="act-timeline" aria-label="Task Timeline">
      <h3 className="act-section-title">Task Timeline</h3>
      {events.length === 0 ? (
        <p className="act-muted">No events recorded for this trace.</p>
      ) : (
        <ol className="act-timeline-list">
          {events.map((ev) => (
            <li key={ev.event_id} className="act-timeline-item">
              <div className="act-timeline-head">
                <span className="act-badge">{ev.event_category}</span>
                <span className="act-badge">{ev.severity}</span>
                <time dateTime={ev.occurred_at}>{ev.occurred_at}</time>
              </div>
              <p className="act-timeline-summary">{ev.safe_summary}</p>
            </li>
          ))}
        </ol>
      )}
      {transitions.length > 0 && (
        <div className="act-transitions">
          <h4>State Transitions</h4>
          <table className="act-table">
            <thead>
              <tr>
                <th>Seq</th>
                <th>Entity</th>
                <th>From</th>
                <th>To</th>
                <th>Actor</th>
                <th>Reason</th>
              </tr>
            </thead>
            <tbody>
              {transitions.map((t) => (
                <tr key={t.transition_id}>
                  <td>{t.sequence_number}</td>
                  <td>
                    {t.entity_kind}:{t.entity_id}
                  </td>
                  <td>{t.from_state}</td>
                  <td>{t.to_state}</td>
                  <td>{t.actor_kind}</td>
                  <td>{t.transition_reason_code}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
