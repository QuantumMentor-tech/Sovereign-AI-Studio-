import React from "react";
import type { DecisionTraceRecord } from "../../shared/decision-trace-contracts.js";

export function DecisionTraceView({ decisions }: { decisions: DecisionTraceRecord[] }) {
  return (
    <section className="act-decisions" aria-label="Decision Traces">
      <h3 className="act-section-title">Decision Traces</h3>
      {decisions.length === 0 ? (
        <p className="act-muted">No decision traces recorded for this trace.</p>
      ) : (
        <div className="act-cards">
          {decisions.map((d) => (
            <article key={d.decision_trace_id} className="act-card">
              <header className="act-card-head">
                <strong>{d.decision_type}</strong>
                <span className="act-badge">{d.decision_result}</span>
              </header>
              <p>{d.safe_summary}</p>
              {d.factors.length > 0 && (
                <ul className="act-factor-list">
                  {d.factors.map((f) => (
                    <li key={f.factor_id}>
                      [{f.result}] {f.factor_category}: {f.safe_description}
                    </li>
                  ))}
                </ul>
              )}
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
