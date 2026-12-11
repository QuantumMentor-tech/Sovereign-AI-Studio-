import React from 'react';
import { Button } from '@sovereign/design-system';
import type { PlanDependencyRecord, PlanStepRecord } from '../../shared/plan-contracts.js';

export interface PlanDependencyViewProps {
  steps: PlanStepRecord[];
  dependencies: PlanDependencyRecord[];
  immutable: boolean;
  onRemoveDependency?: (dependencyId: string) => void;
}

export function PlanDependencyView({
  steps,
  dependencies,
  immutable,
  onRemoveDependency,
}: PlanDependencyViewProps): React.JSX.Element {
  const stepById = new Map(steps.map((s) => [s.plan_step_id, s]));

  if (dependencies.length === 0) {
    return <div style={{ fontSize: 'var(--sov-font-size-200)' }}>No step dependencies defined.</div>;
  }

  return (
    <table aria-label="Plan Dependency Table" className="sov-plan-dep-table">
      <thead>
        <tr>
          <th>Predecessor</th>
          <th>Successor</th>
          {!immutable && <th>Action</th>}
        </tr>
      </thead>
      <tbody>
        {dependencies.map((d) => {
          const pred = stepById.get(d.predecessor_step_id);
          const succ = stepById.get(d.successor_step_id);
          return (
            <tr key={d.dependency_id}>
              <td>{pred ? pred.title : d.predecessor_step_id}</td>
              <td>{succ ? succ.title : d.successor_step_id}</td>
              {!immutable && (
                <td>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => onRemoveDependency?.(d.dependency_id)}
                  >
                    Remove Dependency
                  </Button>
                </td>
              )}
            </tr>
          );
        })}
      </tbody>
    </table>
  );
}
