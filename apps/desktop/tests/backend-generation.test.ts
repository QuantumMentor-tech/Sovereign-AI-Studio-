/**
 * backend-generation.test.ts — Step 21
 */
import { describe, it, expect } from 'vitest';
import { BackendGeneration, captureGeneration } from '../src/main/backend/backend-generation.js';

describe('BackendGeneration', () => {
  it('starts at zero', () => {
    const g = new BackendGeneration();
    expect(g.current).toBe(0);
  });

  it('next() increments and returns new value', () => {
    const g = new BackendGeneration();
    expect(g.next()).toBe(1);
    expect(g.next()).toBe(2);
    expect(g.current).toBe(2);
  });

  it('isCurrent returns true for current gen', () => {
    const g = new BackendGeneration();
    g.next();
    expect(g.isCurrent(1)).toBe(true);
  });

  it('isCurrent returns false for stale gen', () => {
    const g = new BackendGeneration();
    g.next(); // gen = 1
    g.next(); // gen = 2
    expect(g.isCurrent(1)).toBe(false);
  });

  it('invalidate increments gen making callbacks stale', () => {
    const g = new BackendGeneration();
    g.next();
    const stalegen = g.current;
    g.invalidate();
    expect(g.isCurrent(stalegen)).toBe(false);
    expect(g.current).toBe(stalegen + 1);
  });

  it('captureGeneration returns callback that runs when current', () => {
    const g = new BackendGeneration();
    g.next();
    let ran = false;
    const guard = captureGeneration(g);
    guard(() => { ran = true; });
    expect(ran).toBe(true);
  });

  it('captureGeneration returns callback that is skipped when stale', () => {
    const g = new BackendGeneration();
    g.next();
    const guard = captureGeneration(g);
    g.invalidate(); // make stale
    let ran = false;
    guard(() => { ran = true; });
    expect(ran).toBe(false);
  });
});
