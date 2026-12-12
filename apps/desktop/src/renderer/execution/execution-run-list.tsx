import React from "react";
import type { ExecutionRunRecord } from "../../shared/execution-contracts.js";

export function ExecutionRunList({
  runs,
  selectedRunId,
  onSelect,
}: {
  runs: ExecutionRunRecord[];
  selectedRunId: string | null;
  onSelect: (runId: string) => void;
}) {
  return (
    <aside className="exec-run-list" aria-label="Execution Runs">
      <h3 className="exec-section-title">Execution Runs</h3>
      {runs.length === 0 ? (
        <p className="exec-muted">No execution runs recorded.</p>
      ) : (
        <ul className="exec-list">
          {runs.map((run) => (
            <li key={run.execution_run_id}>
              <button
                type="button"
                className={`exec-run-item ${selectedRunId === run.execution_run_id ? "is-selected" : ""}`}
                onClick={() => onSelect(run.execution_run_id)}
              >
                <span className="exec-run-id">{run.execution_run_id}</span>
                <span className={`exec-badge exec-state-${run.state}`}>{run.state}</span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </aside>
  );
}
