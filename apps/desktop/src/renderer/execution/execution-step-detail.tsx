import React from "react";
import type { ExecutionAttemptRecord, ExecutionRunStepRecord } from "../../shared/execution-contracts.js";

export function ExecutionStepDetail({
  step,
  attempts,
}: {
  step: ExecutionRunStepRecord | null;
  attempts: ExecutionAttemptRecord[];
}) {
  if (!step) {
    return (
      <section className="exec-step-detail">
        <p className="exec-muted">Select a step to inspect execution details.</p>
      </section>
    );
  }
  const stepAttempts = attempts.filter((a) => a.execution_step_id === step.execution_step_id);
  return (
    <section className="exec-step-detail" aria-label="Step Details">
      <h3 className="exec-section-title">Step {step.plan_step_id}</h3>
      <dl className="exec-dl">
        <dt>Agent / Skill</dt>
        <dd>
          {step.agent_id} / {step.skill_id}
        </dd>
        <dt>Target</dt>
        <dd>
          {step.current_target_kind ?? "-"} : {step.current_target_id ?? "-"}
        </dd>
        <dt>Attempts / Retries / Fallbacks</dt>
        <dd>
          {step.attempt_count} / {step.retry_count} / {step.fallback_count}
        </dd>
        {step.error_message && (
          <>
            <dt>Error</dt>
            <dd className="exec-error">{step.error_message}</dd>
          </>
        )}
      </dl>
      {stepAttempts.length > 0 && (
        <div className="exec-attempts">
          <h4>Attempts</h4>
          <ul>
            {stepAttempts.map((a) => (
              <li key={a.attempt_id}>
                Attempt #{a.attempt_number}: {a.target_kind}/{a.target_id} — {a.status} (
                {a.duration_ms}ms)
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}
