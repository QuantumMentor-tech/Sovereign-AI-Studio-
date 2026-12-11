/**
 * Accessible Routing Preview & Human Approval Panel (Phase 8 Step 44).
 * Displays classification, sensitivity, capabilities, recommended route, alternatives,
 * cost/privacy state, expiration, and Approve / Reject / Refresh controls.
 * Never executes routes or displays hidden classifier reasoning.
 */
import React from 'react';
import { Button, Card, Stack } from '@sovereign/design-system';
import type { TaskClassificationRecord } from '../../shared/intent-classification-contracts.js';
import type { RoutingDecisionRecord } from '../../shared/task-routing-contracts.js';

export interface RoutingPreviewPanelProps {
  taskSummary: string;
  classification: TaskClassificationRecord | null;
  decision: RoutingDecisionRecord | null;
  onApprove?: (decisionId: string, expectedRevision: number) => void;
  onReject?: (decisionId: string, expectedRevision: number) => void;
  onRefresh?: (decisionId: string) => void;
}

export function RoutingPreviewPanel({
  taskSummary,
  classification,
  decision,
  onApprove,
  onReject,
  onRefresh,
}: RoutingPreviewPanelProps): React.JSX.Element {
  const canAct =
    decision !== null &&
    decision.decision_state !== 'approved' &&
    decision.decision_state !== 'rejected' &&
    decision.decision_state !== 'expired' &&
    decision.recommended_route_type !== 'policy-blocked' &&
    decision.recommended_route_type !== 'unsupported';

  return (
    <Card variant="outlined">
      <Card.Header>
        <div>
          <h3 style={{ margin: 0 }}>Task Routing Preview</h3>
          <p style={{ margin: '4px 0 0', fontSize: 'var(--sov-font-size-200)' }}>
            {taskSummary}
          </p>
        </div>
      </Card.Header>
      <Card.Body>
        <Stack gap={3}>
          {classification && (
            <div aria-label="Task Classification Summary" style={{ fontSize: 'var(--sov-font-size-200)' }}>
              <div><strong>Primary Intent:</strong> {classification.primary_intent}{classification.intent_subtype ? ` (${classification.intent_subtype})` : ''}</div>
              <div><strong>Complexity:</strong> {classification.complexity_band} | <strong>Ambiguity:</strong> {classification.ambiguity_state}</div>
              <div><strong>Sensitivity:</strong> {classification.sensitivity_category} | <strong>Confidence:</strong> {classification.confidence}</div>
              <div><strong>Required Capabilities:</strong> {classification.capability_requirements.join(', ') || 'none'}</div>
            </div>
          )}

          {decision && (
            <div aria-label="Routing Recommendation" style={{ fontSize: 'var(--sov-font-size-200)' }}>
              <div><strong>Recommended Route:</strong> {decision.recommended_route_type}{decision.recommended_target_id ? ` → ${decision.recommended_target_id}` : ''}</div>
              <div><strong>Decision State:</strong> {decision.decision_state} (rev {decision.revision})</div>
              <div><strong>Summary:</strong> {decision.summary}</div>
              <div><strong>Main Reasons:</strong> {decision.primary_reasons.join(' • ')}</div>
              {decision.warning_codes.length > 0 && (
                <div role="status"><strong>Warnings:</strong> {decision.warning_codes.join(', ')}</div>
              )}
              {decision.recommended_route_type === 'external-provider' && (
                <div role="alert" style={{ padding: 6, marginTop: 4, border: '1px solid var(--sov-color-warning, #b26a00)' }}>
                  External-data notice: approving this route prepares an external provider recommendation only; explicit consent and outbound checks apply before transmission.
                </div>
              )}
              <div><strong>Human Action Required:</strong> {decision.human_action_required ? 'Yes' : 'No'}</div>
              <div><strong>Expires At:</strong> {decision.expires_at}</div>

              {decision.candidates.length > 0 && (
                <div style={{ marginTop: 8 }}>
                  <strong>Candidates ({decision.candidates.length}):</strong>
                  <ul style={{ margin: '4px 0', paddingLeft: 18 }}>
                    {decision.candidates.map((c) => (
                      <li key={c.routing_candidate_id}>
                        {c.route_type} ({c.target_display_name}) — {c.eligible ? `Eligible (score ${c.score ?? 0})` : `Blocked: ${c.blocking_reasons.join('; ')}`} | Privacy: {c.privacy_state} | Cost: {c.cost_state}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              <div style={{ display: 'flex', gap: 8, marginTop: 8, flexWrap: 'wrap' }}>
                <Button
                  variant="primary"
                  size="sm"
                  disabled={!canAct}
                  onClick={() => onApprove?.(decision.routing_decision_id, decision.revision)}
                >
                  Approve Route
                </Button>
                <Button
                  variant="secondary"
                  size="sm"
                  disabled={!canAct}
                  onClick={() => onReject?.(decision.routing_decision_id, decision.revision)}
                >
                  Reject Route
                </Button>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => onRefresh?.(decision.routing_decision_id)}
                >
                  Refresh Decision
                </Button>
              </div>
            </div>
          )}
        </Stack>
      </Card.Body>
    </Card>
  );
}
