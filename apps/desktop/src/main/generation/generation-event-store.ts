/**
 * Electron-main generation event store & rate-limited coalescer — Step 36.
 * Tracks monotonic event IDs, sequence numbers, and limits renderer forwarding to <= 20 events/sec.
 */
import {
  GENERATION_PARSER_LIMITS,
  type GenerationEventEnvelope,
} from '../../shared/generation-contracts.js';

export class GenerationEventStore {
  private backendSessionId: string | null = null;
  private lastEventId = 0;
  private readonly lastSeqByRun = new Map<string, number>();
  private readonly lastDeltaForwardMs = new Map<string, number>();
  private readonly pendingDeltas = new Map<string, { event: GenerationEventEnvelope; text: string }>();

  getLastEventId(): number {
    return this.lastEventId;
  }

  getBackendSessionId(): string | null {
    return this.backendSessionId;
  }

  accept(
    event: GenerationEventEnvelope,
    nowMs: number = Date.now(),
  ): { forward: GenerationEventEnvelope | null; flushPending: boolean } {
    if (event.event_type === 'generation.stream-reset') {
      this.backendSessionId = event.backend_session_id;
      this.lastEventId = event.event_id;
      this.lastSeqByRun.clear();
      this.pendingDeltas.clear();
      return { forward: event, flushPending: false };
    }

    if (this.backendSessionId !== null && event.backend_session_id !== this.backendSessionId) {
      this.backendSessionId = event.backend_session_id;
      this.lastSeqByRun.clear();
      this.pendingDeltas.clear();
    } else if (this.backendSessionId === null) {
      this.backendSessionId = event.backend_session_id;
    }

    if (event.event_id <= this.lastEventId) {
      return { forward: null, flushPending: false };
    }
    this.lastEventId = event.event_id;

    if (event.event_type === 'generation.delta') {
      const prevSeq = this.lastSeqByRun.get(event.generation_run_id) ?? 0;
      if (event.generation_sequence <= prevSeq) {
        return { forward: null, flushPending: false };
      }
      this.lastSeqByRun.set(event.generation_run_id, event.generation_sequence);

      const minIntervalMs = Math.floor(1000 / GENERATION_PARSER_LIMITS.MAX_RENDERER_EVENTS_PER_SEC);
      const lastSent = this.lastDeltaForwardMs.get(event.generation_run_id) ?? 0;
      const deltaText = typeof event.payload.text_delta === 'string' ? event.payload.text_delta : '';

      if (nowMs - lastSent < minIntervalMs) {
        const existing = this.pendingDeltas.get(event.generation_run_id);
        this.pendingDeltas.set(event.generation_run_id, {
          event,
          text: (existing?.text ?? '') + deltaText,
        });
        return { forward: null, flushPending: false };
      }

      const existing = this.pendingDeltas.get(event.generation_run_id);
      this.pendingDeltas.delete(event.generation_run_id);
      this.lastDeltaForwardMs.set(event.generation_run_id, nowMs);
      if (existing) {
        const mergedText = existing.text + deltaText;
        const firstOffset = typeof existing.event.payload.character_offset === 'number'
          ? existing.event.payload.character_offset
          : event.payload.character_offset;
        return {
          forward: {
            ...event,
            payload: {
              ...event.payload,
              text_delta: mergedText,
              character_offset: firstOffset,
            },
          },
          flushPending: false,
        };
      }
      return { forward: event, flushPending: false };
    }

    // Non-delta / terminal event: flush any pending coalesced delta first
    return { forward: event, flushPending: this.pendingDeltas.has(event.generation_run_id) };
  }

  drainPending(generationRunId: string): GenerationEventEnvelope | null {
    const entry = this.pendingDeltas.get(generationRunId);
    if (!entry) return null;
    this.pendingDeltas.delete(generationRunId);
    return {
      ...entry.event,
      payload: {
        ...entry.event.payload,
        text_delta: entry.text,
      },
    };
  }

  reset(): void {
    this.backendSessionId = null;
    this.lastEventId = 0;
    this.lastSeqByRun.clear();
    this.lastDeltaForwardMs.clear();
    this.pendingDeltas.clear();
  }
}
