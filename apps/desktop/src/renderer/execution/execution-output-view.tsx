import React from "react";
import type { ExecutionStepOutputRecord } from "../../shared/execution-contracts.js";

export function ExecutionOutputView({ outputs }: { outputs: ExecutionStepOutputRecord[] }) {
  return (
    <section className="exec-output-view" aria-label="Step Outputs">
      <h3 className="exec-section-title">Step Outputs</h3>
      {outputs.length === 0 ? (
        <p className="exec-muted">No outputs persisted yet.</p>
      ) : (
        <div className="exec-output-cards">
          {outputs.map((out) => (
            <article
              key={out.output_id}
              className={`exec-output-card ${out.rolled_back ? "is-rolled-back" : out.is_active ? "is-active" : "is-superseded"}`}
            >
              <header className="exec-output-meta">
                <span>
                  Step {out.plan_step_id} (#{out.output_index})
                </span>
                <span>
                  {out.rolled_back
                    ? "Rolled Back"
                    : out.is_active
                    ? "Active"
                    : `Superseded`}
                  {" · "}
                  {out.byte_size} bytes
                </span>
              </header>
              <pre className="exec-output-body">{out.content_text}</pre>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}
