/**
 * backend-lifecycle-invariants.test.ts — Step 21
 */
import { describe, it, expect } from 'vitest';
import { checkInvariants, assertInvariants } from '../src/main/backend/backend-lifecycle-invariants.js';

const BASE = {
  state: 'ready' as const,
  hasChild: true,
  hasToken: true,
  hasClient: true,
  hasHealthTimer: true,
  hasStartupParser: false,
  isFinalQuit: false,
  statusRevision: 1,
};

describe('Lifecycle invariant checks', () => {
  it('ready state with child/token/client/timer passes all invariants', () => {
    expect(checkInvariants(BASE)).toHaveLength(0);
  });

  it('stopped state with token is a violation', () => {
    const violations = checkInvariants({ ...BASE, state: 'stopped', hasToken: true, hasHealthTimer: false, hasClient: false, hasChild: false });
    expect(violations.some(v => v.invariantId === 'no-token-in-stopped-state')).toBe(true);
  });

  it('stopped state with client is a violation', () => {
    const violations = checkInvariants({ ...BASE, state: 'stopped', hasClient: true, hasToken: false, hasHealthTimer: false, hasChild: false });
    expect(violations.some(v => v.invariantId === 'no-client-in-stopped-state')).toBe(true);
  });

  it('idle state with health timer is a violation', () => {
    const violations = checkInvariants({ ...BASE, state: 'idle', hasHealthTimer: true, hasToken: false, hasClient: false, hasChild: false });
    expect(violations.some(v => v.invariantId === 'no-health-timer-outside-ready')).toBe(true);
  });

  it('unavailable state with child is a violation', () => {
    const violations = checkInvariants({ ...BASE, state: 'unavailable', hasChild: true, hasToken: false, hasClient: false, hasHealthTimer: false });
    expect(violations.some(v => v.invariantId === 'no-child-in-unavailable')).toBe(true);
  });

  it('starting state after final quit is a violation', () => {
    const violations = checkInvariants({ ...BASE, state: 'starting', isFinalQuit: true, hasHealthTimer: false });
    expect(violations.some(v => v.invariantId === 'no-start-after-quit')).toBe(true);
  });

  it('negative revision is a violation', () => {
    const violations = checkInvariants({ ...BASE, statusRevision: -1 });
    expect(violations.some(v => v.invariantId === 'valid-revision')).toBe(true);
  });

  it('assertInvariants throws on violation', () => {
    expect(() => assertInvariants({ ...BASE, state: 'stopped', hasToken: true, hasHealthTimer: false, hasClient: false, hasChild: false })).toThrow();
  });

  it('valid stopped state passes', () => {
    expect(checkInvariants({ ...BASE, state: 'stopped', hasToken: false, hasClient: false, hasHealthTimer: false, hasChild: false })).toHaveLength(0);
  });
});
