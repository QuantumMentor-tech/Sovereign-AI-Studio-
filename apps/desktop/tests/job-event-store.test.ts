/**
 * JobEventStore — Step 23 desktop test.
 */
import { describe, it, expect, beforeEach } from 'vitest';
import { JobEventStore } from '../src/main/jobs/job-event-store.js';

describe('JobEventStore', () => {
  let store: JobEventStore;

  beforeEach(() => {
    store = new JobEventStore();
  });

  it('starts with null lastEventId and sessionId', () => {
    expect(store.lastEventId).toBeNull();
    expect(store.sessionId).toBeNull();
  });

  it('starts in disconnected status', () => {
    expect(store.streamStatus).toBe('disconnected');
  });

  it('applyEvent records lastEventId and sessionId', () => {
    store.applyEvent(5, 'sess-abc');
    expect(store.lastEventId).toBe(5);
    expect(store.sessionId).toBe('sess-abc');
    expect(store.streamStatus).toBe('connected');
  });

  it('applyEvent advances lastEventId', () => {
    store.applyEvent(3, 'sess-1');
    store.applyEvent(7, 'sess-1');
    expect(store.lastEventId).toBe(7);
  });

  it('applySessionChange clears lastEventId and sets new session', () => {
    store.applyEvent(10, 'sess-1');
    store.applySessionChange('sess-2');
    expect(store.sessionId).toBe('sess-2');
    expect(store.lastEventId).toBeNull();
  });

  it('setStatus updates streamStatus', () => {
    store.setStatus('degraded');
    expect(store.streamStatus).toBe('degraded');
  });

  it('reset clears all state', () => {
    store.applyEvent(10, 'sess-1');
    store.reset();
    expect(store.lastEventId).toBeNull();
    expect(store.sessionId).toBeNull();
    expect(store.streamStatus).toBe('disconnected');
  });
});
