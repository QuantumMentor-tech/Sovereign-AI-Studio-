// @vitest-environment jsdom
import React from 'react';
import { render, screen, waitFor } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';

import { AgentRegistryPage } from '../../src/renderer/agents/agent-registry-page.js';

describe('Agent Registry Step 46 UI', () => {
  it('renders built-in agents and skills without any Run Agent button', async () => {
    const mockBridge = {
      agents: {
        list: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            items: [
              {
                agent_id: 'general-assistant',
                display_name: 'General Assistant',
                description: 'General assistant',
                agent_category: 'general',
                current_version: '1.0.0',
                status: 'disabled',
                risk_level: 'moderate',
                human_review_policy: 'risk-based',
                created_by: 'sovereign-built-in',
                created_at: '2026-12-11T00:00:00Z',
                updated_at: '2026-12-11T00:00:00Z',
                enabled: false,
                enable_revision: 1,
                manifest: { permission_profile: ['project-read'] },
                manifest_checksum: 'abc',
              },
            ],
          },
        }),
        listSkills: vi.fn().mockResolvedValue({ ok: true, data: { items: [] } }),
        getCompatibility: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            compatibility: {
              entity_kind: 'agent',
              entity_id: 'general-assistant',
              result: 'compatible-with-warning',
              reasons: [],
              warnings: ['future skill'],
            },
          },
        }),
      },
      skills: {
        list: vi.fn().mockResolvedValue({
          ok: true,
          data: {
            items: [
              {
                skill_id: 'text.answer',
                display_name: 'Answer Question',
                description: 'Answer question',
                skill_category: 'general',
                current_version: '1.0.0',
                status: 'future',
                risk_level: 'low',
                created_by: 'sovereign-built-in',
                created_at: '2026-12-11T00:00:00Z',
                updated_at: '2026-12-11T00:00:00Z',
                manifest: {},
                manifest_checksum: 'def',
              },
            ],
          },
        }),
      },
    };

    Object.defineProperty(window, 'sovereign', {
      value: mockBridge,
      configurable: true,
    });

    render(<AgentRegistryPage />);

    await waitFor(() => {
      expect(screen.getAllByText(/General Assistant/i).length).toBeGreaterThan(0);
    });
    expect(screen.getByText(/Answer Question/i)).toBeTruthy();
    expect(screen.queryByRole('button', { name: /Run Agent/i })).toBeNull();
  });
});
