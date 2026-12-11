/**
 * Shared Plan Validation & Simulation contracts (Phase 8 Step 45).
 */

export type ValidationResultStatus = 'valid' | 'valid-with-warnings' | 'invalid' | 'blocked';

export interface PlanSimulationReport {
  plan_id: string;
  ordered_step_ids: string[];
  unavailable_routes: string[];
  missing_capabilities: string[];
  blocked_step_ids: string[];
  human_checkpoint_step_ids: string[];
  warnings: string[];
  ready_for_approval: boolean;
}
