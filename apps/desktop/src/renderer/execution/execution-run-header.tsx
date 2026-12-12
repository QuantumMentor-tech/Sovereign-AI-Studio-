import React from "react";
import type { ExecutionRunRecord } from "../../shared/execution-contracts.js";

export function ExecutionRunHeader({
  run,
  onCancel,
  onTerminate,
}: {
  run: ExecutionRunRecord;
  onCancel: () => void;
  onTerminate: () => void;
}) {
  const active = ["queued", "validating", "running", "paused-for-human"].includes(run.state);
  return (
    <header className="exec-run-header">
      <div>
        <h2 className="exec-title">Run {run.execution_run_id}</h2>
        <p className="exec-meta">
          Plan: <code>{run.plan_id}</code> (rev {run.plan_revision}) | Retries: {run.total_retries}/
          {run.max_retries_per_run}
        </p>
      </div>
      <div className="exec-header-actions">
        <span className={`exec-badge exec-state-${run.state}`}>{run.state}</span>
        {active && (
          <>
            <button type="button" className="exec-btn exec-btn-warn" onClick={onCancel}>
              Cancel Run
            </button>
            <button type="button" className="exec-btn exec-btn-danger" onClick={onTerminate}>
              Terminate
            </button>
          </>
        )}
      </div>
    </header>
  );
}
