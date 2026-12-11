/**
 * Shared Human Approval Gate contracts (Phase 8 Step 48).
 */

export type ApprovalGateKind =
  | 'external-data-transfer'
  | 'external-cost'
  | 'persistent-change'
  | 'send-communication'
  | 'publish-content'
  | 'high-risk-output'
  | 'fallback-route'
  | 'sensitive-data-use'
  | 'destructive-action'
  | 'credential-change'
  | 'security-setting-change';

export type ApprovalScope = 'one-action' | 'one-plan-step' | 'one-execution-run' | 'one-session-request';

export type ApprovalState =
  | 'pending'
  | 'approved'
  | 'approved-with-conditions'
  | 'denied'
  | 'expired'
  | 'revoked'
  | 'superseded'
  | 'invalid';

export interface ApprovalRequestRecord {
  approval_request_id: string;
  plan_id: string;
  plan_revision: number;
  plan_step_id: string;
  selection_decision_id: string;
  agent_id: string;
  agent_version: string;
  skill_id: string;
  skill_version: string;
  gate_kind: ApprovalGateKind;
  risk_level: string;
  approval_scope: ApprovalScope;
  status: ApprovalState;
  safe_action_summary: string;
  data_categories: string[];
  target_summary: string;
  cost_summary: string;
  permission_summary: string;
  conditions: Record<string, unknown>;
  expires_at: string;
  revision: number;
  created_at: string;
  updated_at: string;
}

export interface ApproveApprovalInput {
  expected_revision: number;
  approval_scope?: ApprovalScope;
  machine_enforceable_conditions?: Record<string, unknown>;
  confirmation: boolean;
}
