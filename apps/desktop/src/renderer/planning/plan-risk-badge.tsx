import React from 'react';
import type { RiskLevel } from '../../shared/plan-contracts.js';

export function PlanRiskBadge({ riskLevel }: { riskLevel: RiskLevel }): React.JSX.Element {
  return (
    <span
      className={`sov-plan-risk sov-plan-risk--${riskLevel}`}
      aria-label={`Risk level: ${riskLevel}`}
    >
      Risk: {riskLevel.toUpperCase()}
    </span>
  );
}
