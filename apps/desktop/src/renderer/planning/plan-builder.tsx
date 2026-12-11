import React from 'react';
import { Card, Stack } from '@sovereign/design-system';
import type {
  ExecutionPlanRecord,
  PlanStepAddRequest,
} from '../../shared/plan-contracts.js';
import type { PlanSimulationReport } from '../../shared/plan-validation-contracts.js';
import { PlanApprovalControls } from './plan-approval-controls.js';
import { PlanDependencyView } from './plan-dependency-view.js';
import { PlanRiskBadge } from './plan-risk-badge.js';
import { PlanSimulationPanel } from './plan-simulation-panel.js';
import { PlanStepEditor } from './plan-step-editor.js';
import { PlanStepList } from './plan-step-list.js';
import { PlanValidationPanel } from './plan-validation-panel.js';

export interface PlanBuilderProps {
  plan: ExecutionPlanRecord;
  simulation?: PlanSimulationReport | null;
  onAddStep?: (planId: string, req: PlanStepAddRequest) => void;
  onRemoveStep?: (planId: string, stepId: string) => void;
  onRemoveDependency?: (planId: string, depId: string) => void;
  onValidate?: (planId: string) => void;
  onSimulate?: (planId: string) => void;
  onApprove?: (planId: string, expectedRevision: number) => void;
  onReject?: (planId: string, expectedRevision: number) => void;
  onRevise?: (planId: string) => void;
}

export function PlanBuilder({
  plan,
  simulation = null,
  onAddStep,
  onRemoveStep,
  onRemoveDependency,
  onValidate,
  onSimulate,
  onApprove,
  onReject,
  onRevise,
}: PlanBuilderProps): React.JSX.Element {
  const immutable =
    plan.state === 'approved' ||
    plan.state === 'superseded' ||
    plan.state === 'expired';

  return (
    <Card variant="outlined">
      <Card.Header>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%', gap: 12, flexWrap: 'wrap' }}>
          <div>
            <h3 style={{ margin: 0 }}>{plan.title}</h3>
            <p style={{ margin: '4px 0 0', fontSize: 'var(--sov-font-size-200)' }}>
              State: <strong role="status">{plan.state}</strong> | Version {plan.plan_version} (rev {plan.revision}) | Checkpoints: {plan.human_checkpoint_count}
            </p>
          </div>
          <PlanRiskBadge riskLevel={plan.risk_level} />
        </div>
      </Card.Header>
      <Card.Body>
        <Stack gap={3}>
          <div style={{ fontSize: 'var(--sov-font-size-200)' }}>{plan.summary}</div>
          <PlanStepList
            steps={plan.steps}
            immutable={immutable}
            onRemoveStep={(sid) => onRemoveStep?.(plan.plan_id, sid)}
          />
          <PlanStepEditor
            disabled={immutable}
            onAddStep={(req) => onAddStep?.(plan.plan_id, req)}
          />
          <PlanDependencyView
            steps={plan.steps}
            dependencies={plan.dependencies}
            immutable={immutable}
            onRemoveDependency={(did) => onRemoveDependency?.(plan.plan_id, did)}
          />
          <PlanValidationPanel validations={plan.validations} />
          <PlanSimulationPanel simulation={simulation} />
          <PlanApprovalControls
            plan={plan}
            {...(onValidate ? { onValidate } : {})}
            {...(onSimulate ? { onSimulate } : {})}
            {...(onApprove ? { onApprove } : {})}
            {...(onReject ? { onReject } : {})}
            {...(onRevise ? { onRevise } : {})}
          />
        </Stack>
      </Card.Body>
    </Card>
  );
}
