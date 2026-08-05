/**
 * backend-stale-events.test.ts — Step 21
 * Tests stale-event rejection using generation guards.
 */
import { describe, it, expect, vi } from 'vitest';
import { BackendGeneration, captureGeneration } from '../src/main/backend/backend-generation.js';

describe('Stale event rejection', () => {
  it('stale callback from generation 1 is ignored after generation 2', () => {
    const gen = new BackendGeneration();
    gen.next(); // gen = 1
    const guard1 = captureGeneration(gen);

    gen.next(); // gen = 2 — gen 1 is now stale

    let called = false;
    guard1(() => { called = true; });
    expect(called).toBe(false);
  });

  it('current generation callback executes', () => {
    const gen = new BackendGeneration();
    gen.next();
    const guard = captureGeneration(gen);
    let called = false;
    guard(() => { called = true; });
    expect(called).toBe(true);
  });

  it('multiple stale callbacks are all ignored', () => {
    const gen = new BackendGeneration();
    gen.next(); // 1
    const guards = [captureGeneration(gen), captureGeneration(gen), captureGeneration(gen)];

    gen.invalidate(); // all 3 become stale

    let callCount = 0;
    for (const guard of guards) {
      guard(() => { callCount++; });
    }
    expect(callCount).toBe(0);
  });

  it('invalidate makes current callbacks stale', () => {
    const gen = new BackendGeneration();
    gen.next();
    const guard = captureGeneration(gen);
    gen.invalidate();
    let called = false;
    guard(() => { called = true; });
    expect(called).toBe(false);
  });

  it('new callback after invalidate runs normally', () => {
    const gen = new BackendGeneration();
    gen.next(); // gen 1
    gen.invalidate(); // gen 2
    const guard = captureGeneration(gen); // captures gen 2
    let called = false;
    guard(() => { called = true; });
    expect(called).toBe(true);
  });

  it('stale startup descriptor from gen 1 cannot affect gen 2 status', () => {
    // Simulate: gen 1 parser resolves after gen 2 is current
    const gen = new BackendGeneration();
    gen.next(); // gen 1
    const guard1 = captureGeneration(gen);
    gen.next(); // gen 2

    let statusChanged = false;
    guard1(() => { statusChanged = true; }); // gen 1 callback — should be stale
    expect(statusChanged).toBe(false);
  });

  it('stale exit callback from gen 1 cannot fail gen 2', () => {
    const gen = new BackendGeneration();
    gen.next(); // gen 1
    const exitGuard = captureGeneration(gen);
    gen.next(); // gen 2 — gen 1 exit is now stale

    let wouldHaveFailed = false;
    exitGuard(() => { wouldHaveFailed = true; });
    expect(wouldHaveFailed).toBe(false);
  });
});
