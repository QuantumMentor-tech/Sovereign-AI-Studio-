// @vitest-environment jsdom
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';

import { validateApproveInput } from '../../src/main/authorization/authorization-validation.js';
import { ApprovalQueuePanel } from '../../src/renderer/components/approval-queue-panel.js';
import type { ApprovalRequestRecord } from '../../src/shared/approval-contracts.js';

describe('Authorization Step 48 (IPC validation & ApprovalQueuePanel UI)', () => {
  it('rejects renderer permission widening and unsupported conditions', () => {
    expect(() =>
      validateApproveInput({
        expected_revision: 1,
        confirmation: true,
        permissions: ['future-system.modify'],
      })
    ).toThrow(/widen permissions/i);

    expect(() =>
      validateApproveInput({
        expected_revision: 1,
        confirmation: true,
        machine_enforceable_conditions: { arbitrary_exec: true },
      })
    ).toThrow(/Unsupported condition/i);
  });

  it('renders approval queue, revocation controls, and Stop All External AI Activity without execute', () => {
    const ap: ApprovalRequestRecord = {
      approval_request_id: 'apreq-1',
      plan_id: 'plan-1',
      plan_revision: 1,
      plan_step_id: 'pstep-1',
      selection_decision_id: 'seldec-1',
      agent_id: 'general-assistant',
      agent_version: '1.0.0',
      skill_id: 'text.answer',
      skill_version: '1.0.0',
      gate_kind: 'external-data-transfer',
      risk_level: 'moderate',
      approval_scope: 'one-plan-step',
      status: 'pending',
      safe_action_summary: 'Execute step via General Assistant / Answer Question',
      data_categories: ['internal'],
      target_summary: 'external-provider-model:openai',
      cost_summary: 'within-budget',
      permission_summary: 'plan.read, external-provider.generate',
      conditions: {},
      expires_at: '2026-12-11T00:10:00Z',
      revision: 1,
      created_at: '2026-12-11T00:00:00Z',
      updated_at: '2026-12-11T00:00:00Z',
    };

    const onApprove = vi.fn();
    const onDeny = vi.fn();
    const onEmergencyStop = vi.fn();

    render(
      <ApprovalQueuePanel
        approvals={[ap]}
        onApprove={onApprove}
        onDeny={onDeny}
        onEmergencyStop={onEmergencyStop}
      />
    );

    expect(screen.getByText(/Permission & Approval Queue/i)).toBeTruthy();
    expect(screen.getByText(/external-data-transfer/i)).toBeTruthy();
    expect(screen.queryByRole('button', { name: /Execute/i })).toBeNull();

    fireEvent.click(screen.getByRole('button', { name: /^Approve$/i }));
    expect(onApprove).toHaveBeenCalledWith('apreq-1', 1);

    fireEvent.click(screen.getByRole('button', { name: /^Deny$/i }));
    expect(onDeny).toHaveBeenCalledWith('apreq-1', 1);

    fireEvent.click(screen.getByRole('button', { name: /Stop All External AI Activity/i }));
    expect(onEmergencyStop).toHaveBeenCalled();
  });
});
