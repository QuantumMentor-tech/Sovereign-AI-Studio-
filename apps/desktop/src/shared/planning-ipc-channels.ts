/**
 * Typed IPC channel constants for Phase 8 Step 45:
 * Planning and Task-Decomposition Engine. No execute channel exists.
 */

export const PLANNING_IPC_CHANNELS = {
  CREATE_PLAN: 'sovereign:planning:createPlan',
  LIST_PLANS: 'sovereign:planning:listPlans',
  GET_PLAN: 'sovereign:planning:getPlan',
  VALIDATE_PLAN: 'sovereign:planning:validatePlan',
  SIMULATE_PLAN: 'sovereign:planning:simulatePlan',
  APPROVE_PLAN: 'sovereign:planning:approvePlan',
  REJECT_PLAN: 'sovereign:planning:rejectPlan',
  REVISE_PLAN: 'sovereign:planning:revisePlan',
  ADD_STEP: 'sovereign:planning:addStep',
  UPDATE_STEP: 'sovereign:planning:updateStep',
  REMOVE_STEP: 'sovereign:planning:removeStep',
  ADD_DEPENDENCY: 'sovereign:planning:addDependency',
  REMOVE_DEPENDENCY: 'sovereign:planning:removeDependency',
} as const;
