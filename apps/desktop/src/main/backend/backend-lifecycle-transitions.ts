/**
 * Lifecycle transition validator — Step 21.
 * Defines the approved transition table and validates transitions.
 * Invalid transitions throw in development/tests; return safe error in production.
 */
import type { BackendLifecycleState } from './backend-lifecycle-manager.js';

/** All approved lifecycle state transitions. */
const APPROVED_TRANSITIONS = new Map<BackendLifecycleState, ReadonlySet<BackendLifecycleState>>([
  ['idle',         new Set(['starting', 'unavailable', 'stopping'])],
  ['starting',     new Set(['ready', 'failed', 'stopping', 'unavailable'])],
  ['ready',        new Set(['degraded', 'restarting', 'stopping', 'failed'])],
  ['degraded',     new Set(['ready', 'restarting', 'stopping', 'failed'])],
  ['restarting',   new Set(['ready', 'failed', 'stopping', 'unavailable'])],
  ['failed',       new Set(['starting', 'restarting', 'stopping', 'unavailable'])],
  ['unavailable',  new Set(['starting', 'stopping'])],
  ['stopping',     new Set(['stopped', 'failed'])],
  ['stopped',      new Set(['starting', 'unavailable'])],
]);

export type TransitionReason =
  | 'start_requested'
  | 'start_failed'
  | 'start_succeeded'
  | 'start_cancelled'
  | 'health_degraded'
  | 'health_recovered'
  | 'health_failed_terminal'
  | 'restart_requested'
  | 'restart_succeeded'
  | 'restart_failed'
  | 'stop_requested'
  | 'stop_succeeded'
  | 'stop_failed'
  | 'quit_requested'
  | 'unexpected_exit'
  | 'command_unavailable'
  | 'resume_revalidation';

export class LifecycleTransitionError extends Error {
  constructor(
    public readonly from: BackendLifecycleState,
    public readonly to: BackendLifecycleState,
  ) {
    super(`Invalid lifecycle transition: ${from} -> ${to}`);
    this.name = 'LifecycleTransitionError';
  }
}

/**
 * Returns true when the transition from -> to is approved.
 */
export function canTransition(
  from: BackendLifecycleState,
  to: BackendLifecycleState,
): boolean {
  return APPROVED_TRANSITIONS.get(from)?.has(to) ?? false;
}

/**
 * Assert that the transition is valid.
 * Throws LifecycleTransitionError for invalid transitions.
 */
export function assertTransition(
  from: BackendLifecycleState,
  to: BackendLifecycleState,
  _reason?: TransitionReason,
): void {
  if (!canTransition(from, to)) {
    throw new LifecycleTransitionError(from, to);
  }
}

/** Returns all valid next states from a given state. */
export function getValidNextStates(
  from: BackendLifecycleState,
): readonly BackendLifecycleState[] {
  return [...(APPROVED_TRANSITIONS.get(from) ?? new Set())];
}

/** Export the full approved transition map for documentation/testing. */
export function getTransitionTable(): ReadonlyMap<BackendLifecycleState, ReadonlySet<BackendLifecycleState>> {
  return APPROVED_TRANSITIONS;
}
