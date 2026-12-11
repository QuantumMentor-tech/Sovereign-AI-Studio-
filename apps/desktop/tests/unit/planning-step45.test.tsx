// @vitest-environment jsdom
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';

import { validateDependencyAddRequest, validateStepAddRequest } from '../../src/main/planning/planning-validation.js';
import { PlanBuilder } from '../../src/renderer/planning/plan-builder.js';
import type { ExecutionPlanRecord } from '../../src/shared/plan-contracts.js';

describe('Planning Step 45 (IPC validation & PlanBuilder UI)', () => {
  it('rejects self-dependencies and renderer-supplied validation status', () => {
    expect(() =>
      validateDependencyAddRequest({
        predecessor_step_id: 'step-1',
        successor_step_id: 'step-1',
      })
    ).toThrow(/Self-dependencies/i);

    expect(() =>
      validateStepAddRequest({
        title: 'Test',
        is_valid: true,
      })
    ).toThrow(/validation status/i);
  });

  it('renders plan steps, dependency table, validation, simulation, and approval without execute button', () => {
    const plan: ExecutionPlanRecord = {
      plan_id: 'plan-1',
      task_request_id: 'treq-1',
      routing_decision_id: null,
      plan_version: 1,
      title: 'Plan: Build GGUF parser',
      summary: 'Decomposed coding plan.',
      state: 'ready-for-review',
      planning_strategy: 'deterministic-template',
      complexity: 'moderate',
      risk_level: 'low',
      estimated_step_count: 2,
      human_checkpoint_count: 1,
      supersedes_plan_id: null,
      revision: 1,
      created_at: '2026-12-11T00:00:00Z',
      updated_at: '2026-12-11T00:00:00Z',
      expires_at: '2026-12-12T00:00:00Z',
      steps: [
        {
          plan_step_id: 's1',
          plan_id: 'plan-1',
          sequence_hint: 10,
          title: 'Inspect code',
          description: 'Read target files',
          step_kind: 'analysis',
          required_capabilities: ['code-analysis'],
          preferred_route_type: 'local-model',
          preferred_target_id: null,
          dependencies: [],
          risk_level: 'low',
          requires_human_confirmation: false,
          requires_human_review: false,
          estimated_effort: 'small',
          state: 'proposed',
          revision: 1,
          created_at: '2026-12-11T00:00:00Z',
          updated_at: '2026-12-11T00:00:00Z',
        },
        {
          plan_step_id: 's2',
          plan_id: 'plan-1',
          sequence_hint: 20,
          title: 'Human review',
          description: 'Review diff',
          step_kind: 'human-review',
          required_capabilities: ['user-confirmation'],
          preferred_route_type: 'local-model',
          preferred_target_id: null,
          dependencies: ['s1'],
          risk_level: 'low',
          requires_human_confirmation: true,
          requires_human_review: true,
          estimated_effort: 'small',
          state: 'proposed',
          revision: 1,
          created_at: '2026-12-11T00:00:00Z',
          updated_at: '2026-12-11T00:00:00Z',
        },
      ],
      dependencies: [
        {
          dependency_id: 'dep-1',
          plan_id: 'plan-1',
          predecessor_step_id: 's1',
          successor_step_id: 's2',
          created_at: '2026-12-11T00:00:00Z',
        },
      ],
      validations: [
        {
          validation_id: 'v-1',
          plan_id: 'plan-1',
          category: 'structure',
          result: 'valid',
          step_id: null,
          message: 'Plan passed structure, dependency, and policy validation.',
          created_at: '2026-12-11T00:00:00Z',
        },
      ],
    };

    const onApprove = vi.fn();
    const onSimulate = vi.fn();

    render(
      <PlanBuilder
        plan={plan}
        onApprove={onApprove}
        onSimulate={onSimulate}
      />
    );

    expect(screen.getByText(/Plan: Build GGUF parser/i)).toBeTruthy();
    expect(screen.getByRole('table', { name: /Plan Dependency Table/i })).toBeTruthy();
    expect(screen.queryByRole('button', { name: /Execute/i })).toBeNull();

    fireEvent.click(screen.getByRole('button', { name: /Simulate Plan/i }));
    expect(onSimulate).toHaveBeenCalledWith('plan-1');

    fireEvent.click(screen.getByRole('button', { name: /Approve Plan/i }));
    expect(onApprove).toHaveBeenCalledWith('plan-1', 1);
  });
});
