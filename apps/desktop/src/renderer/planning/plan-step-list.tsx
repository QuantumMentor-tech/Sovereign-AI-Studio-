import React from 'react';
import { Button } from '@sovereign/design-system';
import type { PlanStepRecord } from '../../shared/plan-contracts.js';
import { PlanRiskBadge } from './plan-risk-badge.js';

export interface PlanStepListProps {
  steps: PlanStepRecord[];
  immutable: boolean;
  onSelectStep?: (step: PlanStepRecord) => void;
  onRemoveStep?: (stepId: string) => void;
}

export function PlanStepList({
  steps,
  immutable,
  onSelectStep,
  onRemoveStep,
}: PlanStepListProps): React.JSX.Element {
  const activeSteps = steps.filter((s) => s.state !== 'removed');
  return (
    <ol aria-label="Execution Plan Steps" className="sov-plan-step-list">
      {activeSteps.map((s) => (
        <li key={s.plan_step_id} className="sov-plan-step-item">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8, flexWrap: 'wrap' }}>
            <div>
              <strong>#{s.sequence_hint} {s.title}</strong> ({s.step_kind}) — {s.state}
            </div>
            <div style={{ display: 'flex', gap: 6, alignItems: 'center', flexWrap: 'wrap' }}>
              <PlanRiskBadge riskLevel={s.risk_level} />
              {(s.requires_human_confirmation || s.requires_human_review) && (
                <span className="sov-plan-checkpoint">Human Checkpoint</span>
              )}
              {onSelectStep && !immutable && (
                <Button variant="ghost" size="sm" onClick={() => onSelectStep(s)}>
                  Edit Step
                </Button>
              )}
              {onRemoveStep && !immutable && (
                <Button variant="ghost" size="sm" onClick={() => onRemoveStep(s.plan_step_id)}>
                  Remove Step
                </Button>
              )}
            </div>
          </div>
          <div style={{ fontSize: 'var(--sov-font-size-200)', marginTop: 4 }}>{s.description}</div>
        </li>
      ))}
    </ol>
  );
}
