import React from 'react';
import type { PlanSimulationReport } from '../../shared/plan-validation-contracts.js';

export function PlanSimulationPanel({
  simulation,
}: {
  simulation: PlanSimulationReport | null;
}): React.JSX.Element {
  if (!simulation) {
    return <div style={{ fontSize: 'var(--sov-font-size-200)' }}>No simulation run yet.</div>;
  }
  return (
    <div aria-label="Plan Simulation Summary" style={{ fontSize: 'var(--sov-font-size-200)' }}>
      <div><strong>Simulation Ready for Approval:</strong> {simulation.ready_for_approval ? 'Yes' : 'No'}</div>
      <div><strong>Topological Order ({simulation.ordered_step_ids.length} steps):</strong> {simulation.ordered_step_ids.join(' → ') || 'none'}</div>
      <div><strong>Human Checkpoints:</strong> {simulation.human_checkpoint_step_ids.length}</div>
      {simulation.blocked_step_ids.length > 0 && (
        <div role="alert"><strong>Blocked Steps:</strong> {simulation.blocked_step_ids.join(', ')}</div>
      )}
      {simulation.warnings.length > 0 && (
        <div><strong>Simulation Warnings:</strong> {simulation.warnings.join('; ')}</div>
      )}
    </div>
  );
}
