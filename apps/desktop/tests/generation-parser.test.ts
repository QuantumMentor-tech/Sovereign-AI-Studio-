import { describe, expect, it } from 'vitest';
import { BoundedGenerationSseParser } from '../src/main/generation/generation-event-parser.js';
import { GenerationEventStore } from '../src/main/generation/generation-event-store.js';

function sseLine(id: number, type: string, seq: number, payload: object, session = 'bs-1'): string {
  const env = {
    event_id: id,
    event_type: type,
    backend_session_id: session,
    generation_run_id: 'run-1',
    session_id: 'sess-1',
    generation_sequence: seq,
    occurred_at: '2026-12-10T00:00:00Z',
    payload,
  };
  return `id: ${id}\nevent: ${type}\ndata: ${JSON.stringify(env)}\n\n`;
}

describe('Step 36 SSE parser and event store', () => {
  it('parses split SSE chunks and rejects oversized buffer', () => {
    const parser = new BoundedGenerationSseParser();
    const raw = sseLine(1, 'generation.delta', 1, { text_delta: 'hi', character_offset: 0, generation_sequence: 1 });
    const half = Math.floor(raw.length / 2);
    expect(parser.feed(raw.slice(0, half))).toHaveLength(0);
    const parsed = parser.feed(raw.slice(half));
    expect(parsed).toHaveLength(1);
    expect(parsed[0]?.payload.text_delta).toBe('hi');

    expect(() => parser.feed('x'.repeat(260 * 1024))).toThrow('sse_buffer_overflow');
  });

  it('rejects duplicate sequences and coalesces high-frequency deltas', () => {
    const store = new GenerationEventStore();
    const makeEv = (id: number, seq: number, text: string) => ({
      event_id: id,
      event_type: 'generation.delta' as const,
      backend_session_id: 'bs-1',
      generation_run_id: 'run-1',
      session_id: 'sess-1',
      generation_sequence: seq,
      occurred_at: '2026-12-10T00:00:00Z',
      payload: { text_delta: text, character_offset: seq - 1, generation_sequence: seq },
    });

    const r1 = store.accept(makeEv(1, 1, 'A'), 1000);
    expect(r1.forward?.payload.text_delta).toBe('A');

    // Duplicate sequence rejected
    const dup = store.accept(makeEv(2, 1, 'dup'), 1010);
    expect(dup.forward).toBeNull();

    // Within 50ms -> buffered
    const r2 = store.accept(makeEv(3, 2, 'B'), 1010);
    expect(r2.forward).toBeNull();

    // After 50ms -> flushed together
    const r3 = store.accept(makeEv(4, 3, 'C'), 1060);
    expect(r3.forward?.payload.text_delta).toBe('BC');
  });
});
