/**
 * Deterministic generation event ordering guard — Step 36.
 * Rejects duplicate event IDs, out-of-order sequences, and stale backend sessions.
 */
import type { GenerationEventEnvelope } from '../../shared/generation-contracts.js';

export interface EventOrderingCursor {
  readonly backendSessionId: string | null;
  readonly lastEventId: number;
  readonly lastSequenceByRun: Readonly<Record<string, number>>;
}

export const INITIAL_ORDERING_CURSOR: EventOrderingCursor = {
  backendSessionId: null,
  lastEventId: 0,
  lastSequenceByRun: {},
};

export function shouldAcceptGenerationEvent(
  cursor: EventOrderingCursor,
  event: GenerationEventEnvelope,
): { accepted: boolean; nextCursor: EventOrderingCursor; streamReset: boolean } {
  if (event.event_type === 'generation.stream-reset') {
    return {
      accepted: true,
      streamReset: true,
      nextCursor: {
        backendSessionId: event.backend_session_id,
        lastEventId: event.event_id,
        lastSequenceByRun: {},
      },
    };
  }

  if (cursor.backendSessionId !== null && event.backend_session_id !== cursor.backendSessionId) {
    return {
      accepted: true,
      streamReset: true,
      nextCursor: {
        backendSessionId: event.backend_session_id,
        lastEventId: event.event_id,
        lastSequenceByRun: {},
      },
    };
  }

  if (event.event_id <= cursor.lastEventId) {
    return { accepted: false, nextCursor: cursor, streamReset: false };
  }

  if (event.event_type === 'generation.delta') {
    const prevSeq = cursor.lastSequenceByRun[event.generation_run_id] ?? 0;
    if (event.generation_sequence <= prevSeq) {
      return { accepted: false, nextCursor: cursor, streamReset: false };
    }
    return {
      accepted: true,
      streamReset: false,
      nextCursor: {
        backendSessionId: event.backend_session_id,
        lastEventId: event.event_id,
        lastSequenceByRun: {
          ...cursor.lastSequenceByRun,
          [event.generation_run_id]: event.generation_sequence,
        },
      },
    };
  }

  return {
    accepted: true,
    streamReset: false,
    nextCursor: {
      backendSessionId: event.backend_session_id,
      lastEventId: event.event_id,
      lastSequenceByRun: cursor.lastSequenceByRun,
    },
  };
}
