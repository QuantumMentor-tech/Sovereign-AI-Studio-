import React from 'react';
import type { PlanValidationFinding } from '../../shared/plan-contracts.js';

export function PlanValidationPanel({
  validations,
}: {
  validations: PlanValidationFinding[];
}): React.JSX.Element {
  return (
    <div aria-label="Plan Validation Findings" style={{ fontSize: 'var(--sov-font-size-200)' }}>
      <strong>Validation ({validations.length}):</strong>
      {validations.length === 0 ? (
        <span> Not validated yet.</span>
      ) : (
        <ul style={{ margin: '4px 0', paddingLeft: 18 }}>
          {validations.map((v) => (
            <li key={v.validation_id}>
              [{v.result}] ({v.category}) {v.message}
              {v.step_id ? ` [step ${v.step_id}]` : ''}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
