/**
 * Typed IPC channel constants for Phase 8 Step 48:
 * Permission and Human-Approval Gates. No execute channel exists.
 */

export const AUTHORIZATION_IPC_CHANNELS = {
  CREATE: 'sovereign:authorization:create',
  LIST_APPROVALS: 'sovereign:authorization:listApprovals',
  GET_APPROVAL: 'sovereign:authorization:getApproval',
  APPROVE: 'sovereign:authorization:approve',
  DENY: 'sovereign:authorization:deny',
  REVOKE_APPROVAL: 'sovereign:authorization:revokeApproval',
  GET_GRANT: 'sovereign:authorization:getGrant',
  REVOKE_GRANT: 'sovereign:authorization:revokeGrant',
  REFRESH_GRANT: 'sovereign:authorization:refreshGrant',
  GET_POLICIES: 'sovereign:authorization:getPolicies',
} as const;
