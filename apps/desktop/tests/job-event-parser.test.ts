/**
 * SseLineParser — Step 23 desktop test.
 */
import { describe, it, expect, beforeEach } from 'vitest';
import { SseLineParser, parseSseEvent } from '../src/main/jobs/job-event-parser.js';

describe('SseLineParser', () => {
  let parser: SseLineParser;

  beforeEach(() => {
    parser = new SseLineParser();
  });

  it('parses a complete SSE event', () => {
    const results = parser.feed('id: 1\nevent: job.created\ndata: {"hello":"world"}\n\n');
    expect(results).toHaveLength(1);
    const evt = results[0]!;
    expect(evt).not.toBe('heartbeat');
    if (evt !== 'heartbeat') {
      expect(evt.id).toBe('1');
      expect(evt.event).toBe('job.created');
      expect(evt.data).toBe('{"hello":"world"}');
    }
  });

  it('emits heartbeat for comment lines', () => {
    const results = parser.feed(': heartbeat\n\n');
    expect(results).toContain('heartbeat');
  });

  it('handles split chunks', () => {
    const r1 = parser.feed('id: 1\n');
    expect(r1).toHaveLength(0); // Incomplete
    const r2 = parser.feed('data: test\n\n');
    expect(r2).toHaveLength(1);
  });

  it('handles CRLF line endings', () => {
    const results = parser.feed('id: 2\r\ndata: hello\r\n\r\n');
    expect(results).toHaveLength(1);
    const event = results[0]!;
    if (event !== 'heartbeat') {
      expect(event.data).toBe('hello');
    }
  });

  it('ignores oversized lines', () => {
    const bigLine = 'data: ' + 'x'.repeat(17 * 1024) + '\n\n';
    const results = parser.feed(bigLine);
    // Should not produce a valid event
    expect(results).toHaveLength(0);
  });

  it('resets cleanly', () => {
    parser.feed('id: 1\n');
    parser.reset();
    const results = parser.feed('data: clean\n\n');
    expect(results).toHaveLength(1);
  });

  it('ignores events without data field', () => {
    const results = parser.feed('id: 1\nevent: job.created\n\n');
    expect(results).toHaveLength(0);
  });
});

describe('parseSseEvent', () => {
  const validEnvelope = JSON.stringify({
    event_id: 1,
    event_type: 'job.created',
    backend_session_id: 'sess-1',
    job_id: 'job-1',
    job_revision: 1,
    occurred_at: new Date().toISOString(),
    payload: {},
  });

  it('parses a valid envelope', () => {
    const result = parseSseEvent({ data: validEnvelope });
    expect(result).not.toBeNull();
    expect(result?.event_type).toBe('job.created');
  });

  it('returns null for empty data', () => {
    expect(parseSseEvent({})).toBeNull();
  });

  it('returns null for invalid JSON', () => {
    expect(parseSseEvent({ data: '{invalid}' })).toBeNull();
  });

  it('rejects envelopes with token field', () => {
    const evil = JSON.stringify({ event_id: 1, event_type: 'job.created', backend_session_id: 'x', token: 'secret' });
    expect(parseSseEvent({ data: evil })).toBeNull();
  });

  it('rejects envelopes with auth field', () => {
    const evil = JSON.stringify({ event_id: 1, event_type: 'job.created', backend_session_id: 'x', auth: 'secret' });
    expect(parseSseEvent({ data: evil })).toBeNull();
  });
});
