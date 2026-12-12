import React, { useState } from "react";
import type { ExecutionRunRecord, ExecutionRunStepRecord } from "../../shared/execution-contracts.js";
import type { RollbackRequest, RollbackScope } from "../../shared/rollback-contracts.js";

export function ExecutionRollbackPanel({
  run,
  steps,
  onRollback,
}: {
  run: ExecutionRunRecord;
  steps: ExecutionRunStepRecord[];
  onRollback: (req: RollbackRequest) => void;
}) {
  const [scope, setScope] = useState<RollbackScope>("full-run");
  const [targetStepId, setTargetStepId] = useState<string>("");
  const [reason, setReason] = useState("user_requested");

  const allowed = ["completed", "failed", "cancelled", "interrupted", "paused-for-human"].includes(
    run.state
  );
  if (!allowed) return null;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const req: RollbackRequest = {
      execution_run_id: run.execution_run_id,
      scope,
      reason: reason.trim() || "user_requested",
    };
    if (scope === "from-step" && targetStepId) {
      req.target_step_id = targetStepId;
    }
    onRollback(req);
  };

  return (
    <section className="exec-rollback-panel" aria-label="Rollback Controls">
      <h3 className="exec-section-title">Logical Rollback</h3>
      <form className="exec-rollback-form" onSubmit={handleSubmit}>
        <label>
          Scope
          <select
            className="exec-input"
            value={scope}
            onChange={(e) => setScope(e.target.value as RollbackScope)}
          >
            <option value="full-run">Full Run</option>
            <option value="from-step">From Step</option>
          </select>
        </label>
        {scope === "from-step" && (
          <label>
            Target Step
            <select
              className="exec-input"
              value={targetStepId}
              onChange={(e) => setTargetStepId(e.target.value)}
            >
              <option value="">Select step...</option>
              {steps.map((s) => (
                <option key={s.execution_step_id} value={s.plan_step_id}>
                  {s.plan_step_id}
                </option>
              ))}
            </select>
          </label>
        )}
        <label>
          Reason
          <input
            type="text"
            className="exec-input"
            value={reason}
            onChange={(e) => setReason(e.target.value)}
          />
        </label>
        <button type="submit" className="exec-btn exec-btn-danger">
          Rollback Outputs
        </button>
      </form>
    </section>
  );
}
