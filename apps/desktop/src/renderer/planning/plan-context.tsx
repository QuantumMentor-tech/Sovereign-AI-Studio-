import React, { createContext, useContext } from 'react';
import type { ExecutionPlanRecord } from '../../shared/plan-contracts.js';
import type { PlanSimulationReport } from '../../shared/plan-validation-contracts.js';

export interface PlanContextValue {
  plan: ExecutionPlanRecord | null;
  simulation: PlanSimulationReport | null;
}

const PlanContext = createContext<PlanContextValue>({ plan: null, simulation: null });

export function PlanProvider({
  value,
  children,
}: {
  value: PlanContextValue;
  children: React.ReactNode;
}): React.JSX.Element {
  return <PlanContext.Provider value={value}>{children}</PlanContext.Provider>;
}

export function usePlanContext(): PlanContextValue {
  return useContext(PlanContext);
}
