/**
 * Typed IPC channel constants for Phase 8 Step 47:
 * Model Selection, Confidence, and Fallback Routing.
 * No execute channel exists.
 */

export const MODEL_SELECTION_IPC_CHANNELS = {
  CREATE: 'sovereign:selection:create',
  GET_REQUEST: 'sovereign:selection:getRequest',
  EVALUATE: 'sovereign:selection:evaluate',
  GET_DECISION: 'sovereign:selection:getDecision',
  LIST_CANDIDATES: 'sovereign:selection:listCandidates',
  GET_FALLBACK_ROUTE: 'sovereign:selection:getFallbackRoute',
  REFRESH: 'sovereign:selection:refresh',
  ACCEPT_FOR_GATING: 'sovereign:selection:acceptForGating',
  REJECT: 'sovereign:selection:reject',
} as const;
