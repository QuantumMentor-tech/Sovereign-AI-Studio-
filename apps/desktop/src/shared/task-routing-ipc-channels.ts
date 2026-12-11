/**
 * Typed IPC channel constants for Phase 8 Step 44:
 * Intent Classification and Task Routing.
 */

export const TASK_ROUTING_IPC_CHANNELS = {
  CREATE_TASK_REQUEST: 'sovereign:routing:createTaskRequest',
  LIST_TASK_REQUESTS: 'sovereign:routing:listTaskRequests',
  GET_TASK_REQUEST: 'sovereign:routing:getTaskRequest',
  CLASSIFY_TASK: 'sovereign:routing:classify',
  ROUTE_TASK: 'sovereign:routing:route',
  GET_DECISION: 'sovereign:routing:getDecision',
  APPROVE_DECISION: 'sovereign:routing:approve',
  REJECT_DECISION: 'sovereign:routing:reject',
  REFRESH_DECISION: 'sovereign:routing:refresh',
} as const;
