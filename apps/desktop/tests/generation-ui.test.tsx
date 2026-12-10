// @vitest-environment jsdom
import { describe, expect, it, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import {
  generationReducer,
  INITIAL_GENERATION_STATE,
} from '../src/renderer/generation/generation-reducer.js';
import { StreamedResponse } from '../src/renderer/generation/streamed-response.js';

describe('Step 36 streaming UI & reducer', () => {
  it('assembles deltas, handles cancelled Not saved state, and interrupts on stream-reset', () => {
    let state = generationReducer(INITIAL_GENERATION_STATE, {
      type: 'EVENT_RECEIVED',
      event: {
        event_id: 1,
        event_type: 'generation.delta',
        backend_session_id: 'bs-1',
        generation_run_id: 'run-1',
        session_id: 'sess-1',
        generation_sequence: 1,
        occurred_at: '2026-12-10T00:00:00Z',
        payload: { text_delta: 'Hello ', character_offset: 0, generation_sequence: 1 },
      },
    });
    expect(state.activeBySession['sess-1']?.temporaryText).toBe('Hello ');

    // Cancelled -> Not saved
    const cancelledState = generationReducer(state, {
      type: 'EVENT_RECEIVED',
      event: {
        event_id: 2,
        event_type: 'generation.cancelled',
        backend_session_id: 'bs-1',
        generation_run_id: 'run-1',
        session_id: 'sess-1',
        generation_sequence: 1,
        occurred_at: '2026-12-10T00:00:01Z',
        payload: { finish_reason: 'cancelled' },
      },
    });
    expect(cancelledState.activeBySession['sess-1']?.notSaved).toBe(true);

    // Backend restart -> stream-reset marks active stream interrupted
    const resetState = generationReducer(state, {
      type: 'EVENT_RECEIVED',
      event: {
        event_id: 1,
        event_type: 'generation.stream-reset',
        backend_session_id: 'bs-2',
        generation_run_id: '',
        session_id: '',
        generation_sequence: 0,
        occurred_at: '2026-12-10T00:00:02Z',
        payload: { reason: 'backend_session_changed' },
      },
    });
    expect(resetState.connectionState).toBe('interrupted');
    expect(resetState.activeBySession['sess-1']?.interrupted).toBe(true);
  });

  it('renders Stop Generation while streaming and Not saved badge when cancelled', () => {
    const onStop = vi.fn();
    const onRefresh = vi.fn();
    const { rerender } = render(
      <StreamedResponse
        connectionState="connected"
        onStop={onStop}
        onRefresh={onRefresh}
        view={{
          generationRunId: 'run-1',
          sessionId: 'sess-1',
          state: 'streaming',
          temporaryText: 'Partial text',
          notSaved: false,
          interrupted: false,
          latestSequence: 1,
          finishReason: null,
          timeToFirstTokenMs: 42,
          generatedTokenCount: 2,
          tokensPerSecond: 12.5,
          durationMs: null,
          safeError: null,
        }}
      />,
    );

    const stopBtn = screen.getByRole('button', { name: 'Stop Generation' });
    fireEvent.click(stopBtn);
    expect(onStop).toHaveBeenCalledTimes(1);

    rerender(
      <StreamedResponse
        connectionState="connected"
        onStop={onStop}
        onRefresh={onRefresh}
        view={{
          generationRunId: 'run-1',
          sessionId: 'sess-1',
          state: 'cancelled',
          temporaryText: 'Partial text',
          notSaved: true,
          interrupted: false,
          latestSequence: 1,
          finishReason: 'cancelled',
          timeToFirstTokenMs: 42,
          generatedTokenCount: 2,
          tokensPerSecond: null,
          durationMs: 120,
          safeError: null,
        }}
      />,
    );
    expect(screen.getByText('Not saved')).toBeTruthy();
    expect(screen.getByRole('button', { name: 'Copy Partial Output' })).toBeTruthy();
  });
});
