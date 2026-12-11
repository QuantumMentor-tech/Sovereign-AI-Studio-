/**
 * Accessible Model Selection & Fallback Route Panel (Phase 8 Step 47).
 * Displays primary target, confidence, candidate scores, fit badges,
 * ordered fallback route (with Step 48 approval marker on external targets),
 * expiration, and Accept for Gating / Reject / Refresh controls.
 * Never executes targets or displays hidden reasoning.
 */
import React from 'react';
import { Button, Card, Stack } from '@sovereign/design-system';
import type { ModelSelectionDecisionRecord } from '../../shared/model-selection-contracts.js';

export interface ModelSelectionPanelProps {
  decision: ModelSelectionDecisionRecord;
  onAcceptForGating?: (decisionId: string, expectedRevision: number) => void;
  onReject?: (decisionId: string, expectedRevision: number) => void;
  onRefresh?: (decisionId: string) => void;
}

export function ModelSelectionPanel({
  decision,
  onAcceptForGating,
  onReject,
  onRefresh,
}: ModelSelectionPanelProps): React.JSX.Element {
  const primary = decision.candidates.find((c) => c.candidate_id === decision.primary_candidate_id) ?? null;
  const canAct =
    decision.decision_state !== 'approved-for-gating' &&
    decision.decision_state !== 'rejected' &&
    decision.decision_state !== 'expired';

  return (
    <Card variant="outlined">
      <Card.Header>
        <div>
          <h3 style={{ margin: 0 }}>Model Selection &amp; Fallback Route</h3>
          <p style={{ margin: '4px 0 0', fontSize: 'var(--sov-font-size-200)' }}>
            State: <strong role="status">{decision.decision_state}</strong> (rev {decision.revision}) | Confidence: <strong>{decision.selection_confidence}</strong> | Expires: {decision.expires_at}
          </p>
        </div>
      </Card.Header>
      <Card.Body>
        <Stack gap={3}>
          <div style={{ fontSize: 'var(--sov-font-size-200)' }}>{decision.safe_summary}</div>

          {primary && (
            <div aria-label="Primary Target" style={{ fontSize: 'var(--sov-font-size-200)', padding: 8, border: '1px solid var(--sov-color-border-subtle, #444)' }}>
              <div><strong>Primary Target:</strong> {primary.execution_target_kind} — {primary.display_name ?? primary.execution_target_id} (Score: {primary.score})</div>
              <div>
                Capability: {primary.capability_match} | Context: {primary.context_fit} | Resource: {primary.resource_fit} | Privacy: {primary.privacy_fit} | Cost: {primary.cost_fit}
              </div>
            </div>
          )}

          {decision.fallback_route && (
            <div aria-label="Ordered Fallback Route" style={{ fontSize: 'var(--sov-font-size-200)' }}>
              <strong>Fallback Route ({decision.fallback_route.route_coverage}, confidence: {decision.fallback_route.route_confidence}):</strong>
              <ol style={{ margin: '4px 0', paddingLeft: 18 }}>
                {decision.fallback_route.targets.map((t) => (
                  <li key={t.fallback_target_id}>
                    #{t.position} {t.execution_target_kind} — {t.target_display_name} (confidence: {t.confidence}) | Privacy: {t.privacy_implication} | Cost: {t.cost_implication}
                    {t.requires_step48_approval && (
                      <span role="note"> — Requires Step 48 External Approval</span>
                    )}
                  </li>
                ))}
              </ol>
              {decision.fallback_route.uncovered_conditions.length > 0 && (
                <div><strong>Uncovered Conditions:</strong> {decision.fallback_route.uncovered_conditions.join(', ')}</div>
              )}
            </div>
          )}

          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
            <Button
              variant="primary"
              size="sm"
              disabled={!canAct || !primary}
              onClick={() => onAcceptForGating?.(decision.selection_decision_id, decision.revision)}
            >
              Accept for Gating
            </Button>
            <Button
              variant="secondary"
              size="sm"
              disabled={!canAct}
              onClick={() => onReject?.(decision.selection_decision_id, decision.revision)}
            >
              Reject Selection
            </Button>
            <Button
              variant="ghost"
              size="sm"
              onClick={() => onRefresh?.(decision.selection_decision_id)}
            >
              Refresh Selection
            </Button>
          </div>
        </Stack>
      </Card.Body>
    </Card>
  );
}
