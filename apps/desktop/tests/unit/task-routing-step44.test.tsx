// @vitest-environment jsdom
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';

import { validateTaskRequestCreateInput } from '../../src/main/orchestration/task-routing-validation.js';
import { RoutingPreviewPanel } from '../../src/renderer/components/routing-preview-panel.js';
import type { TaskClassificationRecord } from '../../src/shared/intent-classification-contracts.js';
import type { RoutingDecisionRecord } from '../../src/shared/task-routing-contracts.js';

describe('Task Routing Step 44 (IPC validation & UI)', () => {
  it('rejects renderer attempts to pass hidden routing scores or safety overrides', () => {
    expect(() =>
      validateTaskRequestCreateInput({
        request_text: 'Write Python code',
        score: 99,
      })
    ).toThrow(/routing scores/i);

    expect(() =>
      validateTaskRequestCreateInput({
        request_text: 'Write Python code',
        is_safe: true,
      })
    ).toThrow(/safety overrides/i);
  });

  it('renders classification, external warning, expiration, and approval controls', () => {
    const cls: TaskClassificationRecord = {
      classification_id: 'tcls-1',
      task_request_id: 'treq-1',
      classifier_version: 'step44-v1.0',
      primary_intent: 'coding',
      intent_subtype: 'coding.generate',
      complexity_band: 'moderate',
      ambiguity_state: 'clear',
      sensitivity_category: 'internal',
      capability_requirements: ['natural-language-generation', 'code-generation'],
      confidence: 'high',
      warning_codes: [],
      created_at: '2026-12-11T00:00:00Z',
    };

    const dec: RoutingDecisionRecord = {
      routing_decision_id: 'rdec-1',
      task_request_id: 'treq-1',
      classification_id: 'tcls-1',
      router_version: 'step44-router-v1.0',
      recommended_route_type: 'external-provider',
      recommended_target_id: 'openai',
      decision_state: 'awaiting-confirmation',
      summary: 'Awaiting confirmation: External provider OpenAI',
      primary_reasons: ['No eligible local model available'],
      warning_codes: ['external_providers_disabled'],
      human_action_required: true,
      expires_at: '2026-12-11T00:15:00Z',
      revision: 1,
      created_at: '2026-12-11T00:00:00Z',
      updated_at: '2026-12-11T00:00:00Z',
      candidates: [],
      policy_evaluations: [],
    };

    const onApprove = vi.fn();
    const onReject = vi.fn();
    const onRefresh = vi.fn();

    render(
      <RoutingPreviewPanel
        taskSummary="Implement merge sort"
        classification={cls}
        decision={dec}
        onApprove={onApprove}
        onReject={onReject}
        onRefresh={onRefresh}
      />
    );

    expect(screen.getByText(/Task Routing Preview/i)).toBeTruthy();
    expect(screen.getByText(/coding\.generate/i)).toBeTruthy();
    expect(screen.getByRole('alert')).toBeTruthy();
    expect(screen.getByText(/2026-12-11T00:15:00Z/)).toBeTruthy();

    fireEvent.click(screen.getByRole('button', { name: /Approve Route/i }));
    expect(onApprove).toHaveBeenCalledWith('rdec-1', 1);

    fireEvent.click(screen.getByRole('button', { name: /Reject Route/i }));
    expect(onReject).toHaveBeenCalledWith('rdec-1', 1);

    fireEvent.click(screen.getByRole('button', { name: /Refresh Decision/i }));
    expect(onRefresh).toHaveBeenCalledWith('rdec-1');
  });
});
