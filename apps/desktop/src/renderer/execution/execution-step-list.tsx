import React from "react";
import type { ExecutionRunStepRecord } from "../../shared/execution-contracts.js";

export function ExecutionStepList({
  steps,
  selectedStepId,
  onSelectStep,
}: {
  steps: ExecutionRunStepRecord[];
  selectedStepId: string | null;
  onSelectStep: (stepId: string) => void;
}) {
  return (
    <section className="exec-step-list" aria-label="Execution Steps">
      <h3 className="exec-section-title">Steps</h3>
      <ul className="exec-list">
        {steps.map((step) => (
          <li key={step.execution_step_id}>
            <button
              type="button"
              className={`exec-step-item ${selectedStepId === step.execution_step_id ? "is-selected" : ""}`}
              onClick={() => onSelectStep(step.execution_step_id)}
            >
              <span>
                #{step.step_order + 1} {step.plan_step_id} ({step.execution_kind})
              </span>
              <span className={`exec-badge exec-state-${step.state}`}>{step.state}</span>
            </button>
          </li>
        ))}
      </ul>
    </section>
  );
}
