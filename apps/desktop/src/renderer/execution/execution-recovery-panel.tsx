import React from "react";
import type { ExecutionRecoveryOptions } from "../../shared/recovery-contracts.js";

export function ExecutionRecoveryPanel({
  recovery,
  onResume,
}: {
  recovery: ExecutionRecoveryOptions | null;
  onResume: () => void;
}) {
  if (!recovery || (!recovery.can_resume && !recovery.outcome_unknown_warning)) {
    return null;
  }

  return (
    <section className="exec-recovery-panel" aria-label="Recovery Options">
      <h3 className="exec-section-title">Execution Recovery</h3>
      {recovery.outcome_unknown_warning && (
        <p className="exec-warning" role="alert">
          Outcome unknown: an external provider call was in flight when the backend restarted.
        </p>
      )}
      {recovery.interrupted_reason && (
        <p className="exec-meta">Reason: {recovery.interrupted_reason}</p>
      )}
      {recovery.can_resume && (
        <button type="button" className="exec-btn exec-btn-primary" onClick={onResume}>
          Resume From Checkpoint
        </button>
      )}
    </section>
  );
}
