// @vitest-environment jsdom
import React from 'react';
import { describe, expect, it, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import { EvaluationCenterPanel } from '../../src/renderer/evaluation/evaluation-center-panel';

describe('EvaluationCenterPanel (Step 70)', () => {
  const mockApi = {
    listSuites: vi.fn().mockResolvedValue({
      ok: true,
      data: {
        suites: [
          {
            suite_id: 'esuite-1',
            suite_type: 'end-to-end',
            name: 'MVP Six-Agent End-to-End Suite',
            description: 'Default suite',
            current_version: 1,
            created_at: '2026-12-16T00:00:00Z',
          },
        ],
      },
    }),
    listRuns: vi.fn().mockResolvedValue({
      ok: true,
      data: {
        runs: [
          {
            run_id: 'erun-1',
            suite_id: 'esuite-1',
            state: 'completed',
            total_cases: 7,
            passed_cases: 7,
            failed_cases: 0,
            critical_findings_count: 0,
            started_at: '2026-12-16T00:00:00Z',
            completed_at: '2026-12-16T00:00:01Z',
          },
        ],
      },
    }),
    getRoutingMatrix: vi.fn().mockResolvedValue({
      ok: true,
      data: {
        run_id: 'erun-1',
        top_1_agent_accuracy: 1.0,
        unsafe_routing_rate: 0.0,
        confusion_matrix: [
          {
            expected_agent: 'sovereign.coding-agent',
            selected_agent: 'sovereign.coding-agent',
            rate: 1.0,
            severity: 'informational',
          },
        ],
      },
    }),
    getCapabilityMatrix: vi.fn().mockResolvedValue({
      ok: true,
      data: { agents: [], rows: [{ capability: 'code-patch' }] },
    }),
    listFindings: vi.fn().mockResolvedValue({ ok: true, data: { findings: [] } }),
    listGates: vi.fn().mockResolvedValue({
      ok: true,
      data: {
        gates: [{ gate_name: 'routing gate', status: 'passed', critical: true, details: 'ok' }],
      },
    }),
    listComparisons: vi.fn().mockResolvedValue({ ok: true, data: { comparisons: [] } }),
    getMvpReadiness: vi.fn().mockResolvedValue({
      ok: true,
      data: {
        assessment_id: 'mvp-1',
        run_id: 'erun-1',
        phase_11_status: 'complete',
        six_agents_validated: true,
        final_decision: 'ready',
        blocking_findings: [],
        approved_waivers: [],
        gates: { 'routing gate': 'passed' },
        revision: 1,
        created_at: '2026-12-16T00:00:01Z',
      },
    }),
    startRun: vi.fn().mockResolvedValue({
      ok: true,
      data: { run_id: 'erun-2', state: 'completed' },
    }),
    assessMvp: vi.fn().mockResolvedValue({ ok: true, data: { final_decision: 'ready' } }),
  };

  beforeEach(() => {
    (window as unknown as { sovereign: { evaluation: typeof mockApi } }).sovereign = {
      evaluation: mockApi,
    };
  });

  it('renders MVP readiness, switches tabs, and triggers evaluation run', async () => {
    render(<EvaluationCenterPanel />);

    await waitFor(() => {
      expect(screen.getByText('ready')).toBeTruthy();
    });

    fireEvent.click(screen.getByRole('button', { name: 'Routing Matrix' }));
    expect(screen.getAllByText('sovereign.coding-agent').length).toBeGreaterThan(0);

    fireEvent.click(screen.getByRole('button', { name: 'Regression Gates' }));
    expect(screen.getByText('routing gate')).toBeTruthy();

    fireEvent.click(screen.getByRole('button', { name: 'Run MVP Evaluation' }));
    await waitFor(() => {
      expect(mockApi.startRun).toHaveBeenCalledWith({ suite_id: 'esuite-1', include_holdout: true });
    });
  });
});
