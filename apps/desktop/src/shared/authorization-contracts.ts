/**
 * Shared Authorization Decision & Grant contracts (Phase 8 Step 48).
 */
import type { ApprovalRequestRecord } from './approval-contracts.js';
import type { ResourceScope } from './permission-contracts.js';

export type AuthorizationDecisionType =
  | 'allowed'
  | 'allowed-with-conditions'
  | 'denied'
  | 'awaiting-human-approval'
  | 'expired'
  | 'revoked'
  | 'invalid';

export type GrantStatus = 'active' | 'consumed' | 'expired' | 'revoked' | 'invalid';

export interface AuthorizationSubject {
  subject_kind: 'agent-skill-binding' | 'deterministic-executor' | 'human';
  agent_id: string;
  agent_version: string;
  skill_id: string;
  skill_version: string;
  plan_id: string;
  plan_revision: number;
  plan_step_id: string;
  selection_decision_id: string;
}

export interface AuthorizationGrantRecord {
  authorization_grant_id: string;
  approval_request_ids: string[];
  subject: AuthorizationSubject;
  permissions: string[];
  resource_scopes: ResourceScope[];
  conditions: Record<string, unknown>;
  policy_version_id: string;
  status: GrantStatus;
  single_use: boolean;
  issued_at: string;
  expires_at: string;
  consumed_at: string | null;
  revision: number;
}

export interface AuthorizationDecisionRecord {
  decision: AuthorizationDecisionType;
  safe_summary: string;
  required_permissions: string[];
  granted_permissions: string[];
  denied_permissions: string[];
  conditions: Record<string, unknown>;
  human_action_required: boolean;
  expires_at: string | null;
  approval_requests: ApprovalRequestRecord[];
  grant: AuthorizationGrantRecord | null;
}
