/**
 * BackendJobEventStream — Step 23 desktop test.
 * Tests the stream class structure and basic behavior.
 */
import { describe, it, expect, vi, afterEach } from 'vitest';
import { BackendJobEventStream } from '../src/main/jobs/backend-job-event-stream.js';

// Vitest mocking of node:http is complex due to native modules.
// We test the stream's public API and dispose behavior.

describe('BackendJobEventStream', () => {
  afterEach(() => {
    vi.restoreAllMocks();
  });

  it('starts in disconnected status', () => {
    const stream = new BackendJobEventStream(9999, 'tok', 1);
    expect(stream.streamStatus).toBe('disconnected');
    stream.dispose();
  });

  it('is an EventEmitter', () => {
    const stream = new BackendJobEventStream(9999, 'tok', 1);
    expect(typeof stream.on).toBe('function');
    expect(typeof stream.off).toBe('function');
    expect(typeof stream.emit).toBe('function');
    stream.dispose();
  });

  it('dispose marks stream as disposed and removes all listeners', () => {
    const stream = new BackendJobEventStream(9999, 'tok', 1);
    const listener = vi.fn();
    stream.on('event', listener);
    stream.dispose();
    stream.emit('event', { event_type: 'job.created' });
    expect(listener).not.toHaveBeenCalled();
  });

  it('can register event listeners before start', () => {
    const stream = new BackendJobEventStream(9999, 'tok', 1);
    const eventHandler = vi.fn();
    const resetHandler = vi.fn();
    stream.on('event', eventHandler);
    stream.on('reset', resetHandler);
    expect(() => stream.dispose()).not.toThrow();
  });

  it('disposes cleanly multiple times', () => {
    const stream = new BackendJobEventStream(9999, 'tok', 1);
    stream.dispose();
    expect(() => stream.dispose()).not.toThrow();
  });

  it('status-change event can be listened on', () => {
    const stream = new BackendJobEventStream(9999, 'tok', 1);
    const handler = vi.fn();
    stream.on('status-change', handler);
    stream.dispose();
  });
});
