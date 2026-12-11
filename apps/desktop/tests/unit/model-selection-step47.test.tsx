// @vitest-environment jsdom
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';

import { validateCreateSelectionInput } from '../../src/main/selection/model-selection-validation.js';
import { ModelSelectionPanel } from '../../src/renderer/components/model-selection-panel.js';
import type { ModelSelectionDecisionRecord } from '../../src/shared/model-selection-contracts.js';

describe('Model Selection Step 47 (IPC validation & UI)', () => {
  it('rejects renderer-supplied scoring weights or arbitrary target IDs', () => {
    expect(() =>
      validateCreateSelectionInput({
        agent_id: 'general-assistant',
        skill_id: 'text.answer',
        factor_weights: { privacy_fit: 0 },
      })
    ).toThrow(/scoring weights/i);

    expect(() =>
      validateCreateSelectionInput({
        agent_id: 'general-assistant',
        skill_id: 'text.answer',
        execution_target_id: 'arbitrary',
      })
    ).toThrow(/arbitrary target IDs/i);
  });

  it('renders primary target, ordered fallback route, Step 48 marker, and gating controls without execute', () => {
    const dec: ModelSelectionDecisionRecord = {
      selection_decision_id: 'seldec-1',
      selection_request_id: 'selreq-1',
      scoring_policy_id: 'sovereign.selection.policy',
      scoring_policy_version: '1.0.0',
      primary_candidate_id: 'c-local',
      selection_confidence: 'high',
      decision_state: 'awaiting-permission-review',
      safe_summary: 'Selected primary target local-model-profile (prof-1)',
      warning_codes: [],
      expires_at: '2026-12-11T00:15:00Z',
      revision: 1,
      created_at: '2026-12-11T00:00:00Z',
      updated_at: '2026-12-11T00:00:00Z',
      candidates: [
        {
          candidate_id: 'c-local',
          selection_decision_id: 'seldec-1',
          execution_target_kind: 'local-model-profile',
          execution_target_id: 'prof-1',
          runtime_or_provider_id: 'llama-cpp',
          model_id: 'mod-1',
          profile_id: 'prof-1',
          eligible: true,
          score: 92,
          capability_match: 'matched',
          context_fit: 'fits',
          resource_fit: 'safe',
          provider_fit: 'ready',
          privacy_fit: 'local',
          cost_fit: 'not-applicable',
          confidence: 'high',
          blocking_reasons: [],
          warning_codes: [],
          score_breakdown: {},
          created_at: '2026-12-11T00:00:00Z',
          display_name: 'Local Coder Q4',
        },
      ],
      evidence: [],
      fallback_route: {
        fallback_route_id: 'fr-1',
        selection_decision_id: 'seldec-1',
        route_confidence: 'high',
        route_coverage: 'primary-with-fallback',
        target_count: 2,
        uncovered_conditions: [],
        status: 'active',
        revision: 1,
        created_at: '2026-12-11T00:00:00Z',
        updated_at: '2026-12-11T00:00:00Z',
        targets: [
          {
            fallback_target_id: 'ft-1',
            fallback_route_id: 'fr-1',
            position: 1,
            candidate_id: 'c-local',
            execution_target_kind: 'local-model-profile',
            execution_target_id: 'prof-1',
            target_display_name: 'Local Coder Q4',
            confidence: 'high',
            triggers: ['target-unavailable'],
            requires_step48_approval: false,
            privacy_implication: 'local',
            cost_implication: 'not-applicable',
          },
          {
            fallback_target_id: 'ft-2',
            fallback_route_id: 'fr-1',
            position: 2,
            candidate_id: 'c-ext',
            execution_target_kind: 'external-provider-model',
            execution_target_id: 'openai',
            target_display_name: 'OpenAI',
            confidence: 'medium',
            triggers: ['target-unavailable'],
            requires_step48_approval: true,
            privacy_implication: 'external-approved',
            cost_implication: 'within-budget',
          },
        ],
      },
    };

    const onAccept = vi.fn();
    render(<ModelSelectionPanel decision={dec} onAcceptForGating={onAccept} />);

    expect(screen.getByText(/Model Selection & Fallback Route/i)).toBeTruthy();
    expect(screen.getByText(/Requires Step 48 External Approval/i)).toBeTruthy();
    expect(screen.queryByRole('button', { name: /Execute/i })).toBeNull();

    fireEvent.click(screen.getByRole('button', { name: /Accept for Gating/i }));
    expect(onAccept).toHaveBeenCalledWith('seldec-1', 1);
  });
});
