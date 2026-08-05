/**
 * backend-lifecycle-transitions.test.ts — Step 21
 * Tests for the explicit lifecycle transition table.
 */
import { describe, it, expect } from 'vitest';
import {
  canTransition,
  assertTransition,
  getValidNextStates,
  getTransitionTable,
  LifecycleTransitionError,
} from '../src/main/backend/backend-lifecycle-transitions.js';
import type { BackendLifecycleState } from '../src/main/backend/backend-lifecycle-manager.js';

const ALL_STATES: BackendLifecycleState[] = [
  'idle', 'starting', 'ready', 'degraded', 'restarting',
  'stopping', 'stopped', 'failed', 'unavailable',
];

describe('Lifecycle transition table', () => {
  // ── Approved transitions ──────────────────────────────────────────────────
  const APPROVED: Array<[BackendLifecycleState, BackendLifecycleState]> = [
    ['idle',        'starting'],
    ['idle',        'unavailable'],
    ['idle',        'stopping'],
    ['starting',    'ready'],
    ['starting',    'failed'],
    ['starting',    'stopping'],
    ['starting',    'unavailable'],
    ['ready',       'degraded'],
    ['ready',       'restarting'],
    ['ready',       'stopping'],
    ['ready',       'failed'],
    ['degraded',    'ready'],
    ['degraded',    'restarting'],
    ['degraded',    'stopping'],
    ['degraded',    'failed'],
    ['restarting',  'ready'],
    ['restarting',  'failed'],
    ['restarting',  'stopping'],
    ['restarting',  'unavailable'],
    ['failed',      'starting'],
    ['failed',      'restarting'],
    ['failed',      'stopping'],
    ['failed',      'unavailable'],
    ['unavailable', 'starting'],
    ['unavailable', 'stopping'],
    ['stopping',    'stopped'],
    ['stopping',    'failed'],
    ['stopped',     'starting'],
    ['stopped',     'unavailable'],
  ];

  for (const [from, to] of APPROVED) {
    it(`canTransition(${from}, ${to}) === true`, () => {
      expect(canTransition(from, to)).toBe(true);
    });
  }

  // ── Invalid transitions ───────────────────────────────────────────────────
  const INVALID: Array<[BackendLifecycleState, BackendLifecycleState]> = [
    ['idle',        'ready'],
    ['stopped',     'degraded'],
    ['unavailable', 'ready'],
    ['stopping',    'restarting'],
    ['idle',        'degraded'],
    ['stopped',     'restarting'],
  ];

  for (const [from, to] of INVALID) {
    it(`canTransition(${from}, ${to}) === false`, () => {
      expect(canTransition(from, to)).toBe(false);
    });
  }

  it('assertTransition throws LifecycleTransitionError for invalid transition', () => {
    expect(() => assertTransition('idle', 'ready')).toThrow(LifecycleTransitionError);
  });

  it('assertTransition does not throw for valid transition', () => {
    expect(() => assertTransition('idle', 'starting')).not.toThrow();
  });

  it('getValidNextStates returns non-empty set for idle', () => {
    expect(getValidNextStates('idle').length).toBeGreaterThan(0);
  });

  it('getValidNextStates returns empty for invalid state', () => {
    expect(getValidNextStates('unknown-state' as BackendLifecycleState).length).toBe(0);
  });

  it('transition table covers all known states', () => {
    const table = getTransitionTable();
    for (const state of ALL_STATES) {
      expect(table.has(state)).toBe(true);
    }
  });

  it('every approved transition is in the table', () => {
    for (const [from, to] of APPROVED) {
      expect(canTransition(from, to)).toBe(true);
    }
  });
});
