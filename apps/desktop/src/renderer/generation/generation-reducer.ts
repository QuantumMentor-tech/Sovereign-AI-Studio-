/**
 * Streaming generation state reducer — Step 36.
 * Handles ordered deltas, snapshot reconciliation, cancellation, and backend restart interruption.
 */
import type {
  GenerationEventEnvelope,
  GenerationSnapshot,
  GenerationState,
} from '../../shared/generation-contracts.js';
import {
  INITIAL_ORDERING_CURSOR,
  shouldAcceptGenerationEvent,
  type EventOrderingCursor,
} from './generation-event-ordering.js';

export type StreamConnectionState =
  | 'connected'
  | 'reconnecting'
  | 'reconciling'
  | 'interrupted';

export interface ActiveGenerationView {
  readonly generationRunId: string;
  readonly sessionId: string;
  readonly state: GenerationState;
  readonly temporaryText: string;
  readonly notSaved: boolean;
  readonly interrupted: boolean;
  readonly latestSequence: number;
  readonly finishReason: string | null;
  readonly timeToFirstTokenMs: number | null;
  readonly generatedTokenCount: number | null;
  readonly tokensPerSecond: number | null;
  readonly durationMs: number | null;
  readonly safeError: string | null;
}

export interface GenerationStoreState {
  readonly cursor: EventOrderingCursor;
  readonly connectionState: StreamConnectionState;
  readonly activeBySession: Readonly<Record<string, ActiveGenerationView>>;
  readonly announcement: string;
}

export const INITIAL_GENERATION_STATE: GenerationStoreState = {
  cursor: INITIAL_ORDERING_CURSOR,
  connectionState: 'connected',
  activeBySession: {},
  announcement: '',
};

export type GenerationAction =
  | { readonly type: 'STARTED_SNAPSHOT'; readonly snapshot: GenerationSnapshot }
  | { readonly type: 'RECONCILED_SNAPSHOT'; readonly snapshot: GenerationSnapshot }
  | { readonly type: 'EVENT_RECEIVED'; readonly event: GenerationEventEnvelope }
  | { readonly type: 'CONNECTION_CHANGED'; readonly connectionState: StreamConnectionState }
  | { readonly type: 'CLEAR_SESSION'; readonly sessionId: string };

function fromSnapshot(snap: GenerationSnapshot, prev?: ActiveGenerationView): ActiveGenerationView {
  return {
    generationRunId: snap.generation_run_id,
    sessionId: snap.session_id,
    state: snap.state,
    temporaryText: snap.assembled_text,
    notSaved: snap.state === 'cancelled',
    interrupted: prev?.interrupted ?? false,
    latestSequence: snap.latest_sequence,
    finishReason: snap.finish_reason,
    timeToFirstTokenMs: snap.time_to_first_token_ms,
    generatedTokenCount: snap.generated_token_count,
    tokensPerSecond: snap.tokens_per_second,
    durationMs: prev?.durationMs ?? null,
    safeError: snap.safe_error,
  };
}

export function generationReducer(
  state: GenerationStoreState,
  action: GenerationAction,
): GenerationStoreState {
  if (action.type === 'CLEAR_SESSION') {
    const next = { ...state.activeBySession };
    delete next[action.sessionId];
    return { ...state, activeBySession: next };
  }

  if (action.type === 'CONNECTION_CHANGED') {
    return {
      ...state,
      connectionState: action.connectionState,
      announcement:
        action.connectionState === 'reconnecting'
          ? 'Reconnecting to local generation stream.'
          : state.announcement,
    };
  }

  if (action.type === 'STARTED_SNAPSHOT' || action.type === 'RECONCILED_SNAPSHOT') {
    const snap = action.snapshot;
    const prev = state.activeBySession[snap.session_id];
    const view = fromSnapshot(snap, prev);
    return {
      ...state,
      connectionState: 'connected',
      activeBySession: {
        ...state.activeBySession,
        [snap.session_id]: view,
      },
    };
  }

  const { event } = action;
  const { accepted, nextCursor, streamReset } = shouldAcceptGenerationEvent(state.cursor, event);
  if (!accepted) return state;

  if (streamReset) {
    const interruptedMap: Record<string, ActiveGenerationView> = {};
    for (const [sid, view] of Object.entries(state.activeBySession)) {
      if (view.state === 'queued' || view.state === 'preparing' || view.state === 'streaming' || view.state === 'cancelling') {
        interruptedMap[sid] = {
          ...view,
          state: 'failed',
          interrupted: true,
          notSaved: true,
          safeError: 'Backend restarted; active generation was interrupted.',
        };
      }
    }
    return {
      ...state,
      cursor: nextCursor,
      connectionState: 'interrupted',
      activeBySession: interruptedMap,
      announcement: 'Local backend restarted. Active generation was interrupted.',
    };
  }

  const sid = event.session_id;
  const prev = state.activeBySession[sid];
  const base: ActiveGenerationView = prev ?? {
    generationRunId: event.generation_run_id,
    sessionId: sid,
    state: 'queued',
    temporaryText: '',
    notSaved: false,
    interrupted: false,
    latestSequence: 0,
    finishReason: null,
    timeToFirstTokenMs: null,
    generatedTokenCount: null,
    tokensPerSecond: null,
    durationMs: null,
    safeError: null,
  };

  switch (event.event_type) {
    case 'generation.created':
      return {
        ...state,
        cursor: nextCursor,
        activeBySession: { ...state.activeBySession, [sid]: { ...base, state: 'queued' } },
      };
    case 'generation.preparing':
      return {
        ...state,
        cursor: nextCursor,
        activeBySession: { ...state.activeBySession, [sid]: { ...base, state: 'preparing' } },
      };
    case 'generation.started':
      return {
        ...state,
        cursor: nextCursor,
        activeBySession: { ...state.activeBySession, [sid]: { ...base, state: 'streaming' } },
      };
    case 'generation.delta': {
      const delta = typeof event.payload.text_delta === 'string' ? event.payload.text_delta : '';
      return {
        ...state,
        cursor: nextCursor,
        activeBySession: {
          ...state.activeBySession,
          [sid]: {
            ...base,
            state: 'streaming',
            temporaryText: base.temporaryText + delta,
            latestSequence: event.generation_sequence,
          },
        },
      };
    }
    case 'generation.metrics':
      return {
        ...state,
        cursor: nextCursor,
        activeBySession: {
          ...state.activeBySession,
          [sid]: {
            ...base,
            timeToFirstTokenMs: typeof event.payload.time_to_first_token_ms === 'number'
              ? event.payload.time_to_first_token_ms : base.timeToFirstTokenMs,
            generatedTokenCount: typeof event.payload.generated_token_count === 'number'
              ? event.payload.generated_token_count : base.generatedTokenCount,
            tokensPerSecond: typeof event.payload.tokens_per_second === 'number'
              ? event.payload.tokens_per_second : base.tokensPerSecond,
            durationMs: typeof event.payload.duration_ms === 'number'
              ? event.payload.duration_ms : base.durationMs,
          },
        },
      };
    case 'generation.completed':
      return {
        ...state,
        cursor: nextCursor,
        announcement: 'Local generation completed.',
        activeBySession: {
          ...state.activeBySession,
          [sid]: {
            ...base,
            state: 'completed',
            notSaved: false,
            finishReason: typeof event.payload.finish_reason === 'string' ? event.payload.finish_reason : 'completed',
            generatedTokenCount: typeof event.payload.generated_token_count === 'number'
              ? event.payload.generated_token_count : base.generatedTokenCount,
            durationMs: typeof event.payload.duration_ms === 'number'
              ? event.payload.duration_ms : base.durationMs,
          },
        },
      };
    case 'generation.cancelled':
      return {
        ...state,
        cursor: nextCursor,
        announcement: 'Generation cancelled. Partial output was not saved.',
        activeBySession: {
          ...state.activeBySession,
          [sid]: {
            ...base,
            state: 'cancelled',
            notSaved: true,
            finishReason: 'cancelled',
          },
        },
      };
    case 'generation.failed': {
      const safeErr = typeof event.payload.safe_error === 'string'
        ? event.payload.safe_error
        : 'Local generation failed.';
      const targetState: GenerationState = event.payload.state === 'timed-out' ? 'timed-out' : 'failed';
      return {
        ...state,
        cursor: nextCursor,
        announcement: `Generation ${targetState}: ${safeErr}`,
        activeBySession: {
          ...state.activeBySession,
          [sid]: {
            ...base,
            state: targetState,
            notSaved: base.temporaryText.length > 0,
            safeError: safeErr,
          },
        },
      };
    }
    case 'generation.snapshot': {
      const snap = event.payload as unknown as GenerationSnapshot;
      return {
        ...state,
        cursor: nextCursor,
        activeBySession: {
          ...state.activeBySession,
          [sid]: fromSnapshot(snap, base),
        },
      };
    }
    default:
      return { ...state, cursor: nextCursor };
  }
}
