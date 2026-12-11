/**
 * Accessible Permission Review, Approval Queue & Revocation Panel (Phase 8 Step 48).
 * Displays pending/approved/denied/expired/revoked approvals, exact scopes,
 * machine-enforceable conditions, Approve / Deny / Revoke Approval / Revoke Grant /
 * Stop All External AI Activity (delegating to Phase 7 Emergency Stop).
 * Never widens permissions or executes actions.
 */
import React from 'react';
import { Button, Card, Stack } from '@sovereign/design-system';
import type { ApprovalRequestRecord } from '../../shared/approval-contracts.js';
import type { AuthorizationDecisionRecord } from '../../shared/authorization-contracts.js';

export interface ApprovalQueuePanelProps {
  approvals: ApprovalRequestRecord[];
  authorization?: AuthorizationDecisionRecord | null;
  onApprove?: (approvalId: string, expectedRevision: number) => void;
  onDeny?: (approvalId: string, expectedRevision: number) => void;
  onRevokeApproval?: (approvalId: string, expectedRevision: number) => void;
  onRevokeGrant?: (grantId: string, expectedRevision: number) => void;
  onEmergencyStop?: () => void;
}

export function ApprovalQueuePanel({
  approvals,
  authorization = null,
  onApprove,
  onDeny,
  onRevokeApproval,
  onRevokeGrant,
  onEmergencyStop,
}: ApprovalQueuePanelProps): React.JSX.Element {
  return (
    <Stack gap={3}>
      <Card variant="outlined">
        <Card.Header>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', width: '100%', gap: 8, flexWrap: 'wrap' }}>
            <div>
              <h3 style={{ margin: 0 }}>Permission &amp; Approval Queue</h3>
              <p style={{ margin: '4px 0 0', fontSize: 'var(--sov-font-size-200)' }}>
                Deny-by-default authorization gates. Approvals are single-scope and time-bounded.
              </p>
            </div>
            <Button
              variant="danger"
              size="sm"
              onClick={() => {
                if (onEmergencyStop) {
                  onEmergencyStop();
                } else {
                  void window.sovereign?.providerSecurity?.emergencyStop();
                }
              }}
            >
              Stop All External AI Activity
            </Button>
          </div>
        </Card.Header>
        <Card.Body>
          <Stack gap={2}>
            {approvals.length === 0 ? (
              <div style={{ fontSize: 'var(--sov-font-size-200)' }}>No approval requests in queue.</div>
            ) : (
              approvals.map((a) => (
                <div
                  key={a.approval_request_id}
                  style={{
                    padding: 8,
                    border: '1px solid var(--sov-color-border-subtle, #333)',
                    fontSize: 'var(--sov-font-size-200)',
                  }}
                >
                  <div>
                    <strong>{a.gate_kind}</strong> | Status: <strong role="status">{a.status}</strong> | Risk: {a.risk_level} | Scope: {a.approval_scope}
                  </div>
                  <div>{a.safe_action_summary}</div>
                  <div>
                    <strong>Target:</strong> {a.target_summary} | <strong>Data:</strong> {a.data_categories.join(', ')} | <strong>Cost:</strong> {a.cost_summary}
                  </div>
                  <div><strong>Permissions:</strong> {a.permission_summary}</div>
                  <div><strong>Expires:</strong> {a.expires_at}</div>
                  <div style={{ display: 'flex', gap: 6, marginTop: 6, flexWrap: 'wrap' }}>
                    {a.status === 'pending' && (
                      <>
                        <Button variant="primary" size="sm" onClick={() => onApprove?.(a.approval_request_id, a.revision)}>
                          Approve
                        </Button>
                        <Button variant="secondary" size="sm" onClick={() => onDeny?.(a.approval_request_id, a.revision)}>
                          Deny
                        </Button>
                      </>
                    )}
                    {(a.status === 'pending' || a.status === 'approved' || a.status === 'approved-with-conditions') && (
                      <Button variant="ghost" size="sm" onClick={() => onRevokeApproval?.(a.approval_request_id, a.revision)}>
                        Revoke Approval
                      </Button>
                    )}
                  </div>
                </div>
              ))
            )}
          </Stack>
        </Card.Body>
      </Card>

      {authorization && (
        <Card variant="outlined">
          <Card.Header>
            <h4 style={{ margin: 0 }}>Authorization Decision: {authorization.decision}</h4>
          </Card.Header>
          <Card.Body>
            <Stack gap={2}>
              <div style={{ fontSize: 'var(--sov-font-size-200)' }}>{authorization.safe_summary}</div>
              {authorization.denied_permissions.length > 0 && (
                <div style={{ fontSize: 'var(--sov-font-size-200)' }}>
                  <strong>Denied Permissions:</strong> {authorization.denied_permissions.join(', ')}
                </div>
              )}
              {authorization.grant && (
                <div style={{ fontSize: 'var(--sov-font-size-200)' }}>
                  <strong>Grant:</strong> {authorization.grant.authorization_grant_id} ({authorization.grant.status}, single-use) | Expires: {authorization.grant.expires_at}
                  {authorization.grant.status === 'active' && (
                    <div style={{ marginTop: 6 }}>
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => onRevokeGrant?.(authorization.grant!.authorization_grant_id, authorization.grant!.revision)}
                      >
                        Revoke Authorization
                      </Button>
                    </div>
                  )}
                </div>
              )}
            </Stack>
          </Card.Body>
        </Card>
      )}
    </Stack>
  );
}
