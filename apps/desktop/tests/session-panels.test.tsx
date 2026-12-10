// @vitest-environment jsdom
import { describe, expect, it, vi, beforeEach } from 'vitest';
import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { LocalSessionsPanel } from '../src/renderer/sessions/local-sessions-panel.js';

const mockSessions = [
  {
    session_id: 's1',
    project_id: 'proj-1',
    workspace_id: null,
    model_id: 'm1',
    model_profile_id: 'p1',
    title: 'Session Alpha',
    system_instruction: 'Be concise.',
    prompt_template_id: null,
    generation_preset_id: null,
    context_strategy: 'automatic-window' as const,
    status: 'active' as const,
    revision: 1,
    created_at: '2026-12-09T00:00:00Z',
    updated_at: '2026-12-09T00:00:00Z',
    archived_at: null,
    last_message_at: null,
  },
  {
    session_id: 's2',
    project_id: 'proj-1',
    workspace_id: null,
    model_id: 'm1',
    model_profile_id: 'p1',
    title: 'Session Beta',
    system_instruction: null,
    prompt_template_id: null,
    generation_preset_id: null,
    context_strategy: 'automatic-window' as const,
    status: 'active' as const,
    revision: 1,
    created_at: '2026-12-09T00:00:00Z',
    updated_at: '2026-12-09T00:00:00Z',
    archived_at: null,
    last_message_at: null,
  },
];

describe('LocalSessionsPanel — Step 35', () => {
  beforeEach(() => {
    Object.defineProperty(window, 'sovereign', {
      configurable: true,
      value: {
        promptTemplates: {
          list: vi.fn().mockResolvedValue({ templates: [], total: 0 }),
          create: vi.fn(),
          get: vi.fn(),
          update: vi.fn(),
          archive: vi.fn(),
          restore: vi.fn(),
        },
        generationPresets: {
          list: vi.fn().mockResolvedValue({ presets: [], total: 0 }),
          create: vi.fn(),
          get: vi.fn(),
          update: vi.fn(),
          archive: vi.fn(),
          restore: vi.fn(),
          checkCompatibility: vi.fn(),
        },
        sessions: {
          list: vi.fn().mockResolvedValue({ sessions: mockSessions, total: 2 }),
          create: vi.fn(),
          get: vi.fn(),
          update: vi.fn(),
          archive: vi.fn(),
          restore: vi.fn(),
          listMessages: vi.fn().mockResolvedValue({ messages: [], total: 0 }),
          previewContext: vi.fn().mockResolvedValue({
            effective_context_limit: 2048,
            reserved_generation_tokens: 512,
            estimated_input_tokens: 20,
            remaining_tokens: 1413,
            included_message_ids: [],
            excluded_message_ids: [],
            truncation_required: false,
            warnings: [],
            estimation_confidence: 'inferred',
          }),
          generate: vi.fn().mockResolvedValue({ job_id: 'j1', session_id: 's1', status: 'queued' }),
        },
      },
    });
  });

  it('renders local persistence notice, loads sessions, previews context, and protects unsaved drafts', async () => {
    render(<LocalSessionsPanel projectId="proj-1" defaultModelId="m1" defaultProfileId="p1" />);

    expect(screen.getByTestId('local-persistence-notice').textContent).toContain(
      'stored locally in the Sovereign database',
    );

    fireEvent.click(screen.getByRole('button', { name: 'Refresh Sessions' }));
    await waitFor(() => {
      expect(screen.getByRole('button', { name: 'Session Alpha' })).toBeTruthy();
    });

    fireEvent.click(screen.getByRole('button', { name: 'Session Alpha' }));
    await waitFor(() => {
      expect(screen.getByLabelText('Prompt message')).toBeTruthy();
    });

    fireEvent.click(screen.getByRole('button', { name: 'Preview Context' }));
    await waitFor(() => {
      expect(screen.getByText(/Effective limit: 2048 tokens/)).toBeTruthy();
    });

    // Type draft and attempt to switch sessions -> unsaved draft warning appears
    const composer = screen.getByLabelText('Prompt message') as HTMLTextAreaElement;
    fireEvent.change(composer, { target: { value: 'Unsaved local draft' } });
    fireEvent.click(screen.getByRole('button', { name: 'Session Beta' }));
    expect(screen.getByText(/unsaved draft in the current session/i)).toBeTruthy();

    // Send clears draft after queued submission
    fireEvent.click(screen.getByRole('button', { name: 'Send' }));
    await waitFor(() => {
      expect((screen.getByLabelText('Prompt message') as HTMLTextAreaElement).value).toBe('');
    });
  });
});
