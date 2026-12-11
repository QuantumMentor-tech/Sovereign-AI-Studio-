import React from 'react';
import { Button } from '@sovereign/design-system';
import type { ExecutionPlanRecord } from '../../shared/plan-contracts.js';

export interface PlanApprovalControlsProps {
  plan: ExecutionPlanRecord;
  onValidate?: (planId: string) => void;
  onSimulate?: (planId: string) => void;
  onApprove?: (planId: string, expectedRevision: number) => void;
  onReject?: (planId: string, expectedRevision: number) => void;
  onRevise?: (planId: string) => void;
}

export function PlanApprovalControls({
  plan,
  onValidate,
  onSimulate,
  onApprove,
  onReject,
  onRevise,
}: PlanApprovalControlsProps): React.JSX.Element {
  const isTerminal =
    plan.state === 'approved' ||
    plan.state === 'rejected' ||
    plan.state === 'expired' ||
    plan.state === 'superseded';

  const hasBlockers = plan.validations.some(
    (v) => v.result === 'blocked' || v.result === 'invalid'
  );

  return (
    <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
      <Button variant="ghost" size="sm" onClick={() => onValidate?.(plan.plan_id)}>
        Validate Plan
      </Button>
      <Button variant="ghost" size="sm" onClick={() => onSimulate?.(plan.plan_id)}>
        Simulate Plan
      </Button>
      <Button
        variant="primary"
        size="sm"
        disabled={isTerminal || hasBlockers}
        onClick={() => onApprove?.(plan.plan_id, plan.revision)}
      >
        Approve Plan
      </Button>
      <Button
        variant="secondary"
        size="sm"
        disabled={isTerminal}
        onClick={() => onReject?.(plan.plan_id, plan.revision)}
      >
        Reject Plan
      </Button>
      <Button variant="secondary" size="sm" onClick={() => onRevise?.(plan.plan_id)}>
        Create Revision
      </Button>
    </div>
  );
}
