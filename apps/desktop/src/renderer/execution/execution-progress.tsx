import React from "react";
import type { ExecutionRunRecord } from "../../shared/execution-contracts.js";

export function ExecutionProgress({ run }: { run: ExecutionRunRecord }) {
  const pct = run.total_steps > 0 ? Math.round((run.completed_steps / run.total_steps) * 100) : 0;
  return (
    <section className="exec-progress" aria-label="Execution Progress">
      <div className="exec-progress-label">
        <span>
          Steps Completed: {run.completed_steps} / {run.total_steps} ({pct}%)
        </span>
        <span>Output Bytes: {run.total_output_bytes}</span>
      </div>
      <div
        className="exec-progress-bar"
        role="progressbar"
        aria-valuenow={pct}
        aria-valuemin={0}
        aria-valuemax={100}
      >
        <div className="exec-progress-fill" style={{ width: `${pct}%` }} />
      </div>
    </section>
  );
}
