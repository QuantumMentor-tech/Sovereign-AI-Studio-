/**
 * Lifecycle invariant validator — Step 21.
 * Validates that lifecycle state is consistent.
 * Never includes secret values in failure messages.
 */
import type { BackendLifecycleState } from './backend-lifecycle-manager.js';

export interface InvariantCheckContext {
  state: BackendLifecycleState;
  hasChild: boolean;
  hasToken: boolean;
  hasClient: boolean;
  hasHealthTimer: boolean;
  hasStartupParser: boolean;
  isFinalQuit: boolean;
  statusRevision: number;
}

export interface InvariantViolation {
  readonly invariantId: string;
  readonly message: string;
  readonly state: string;
}

/** States that must not have an active health timer. */
const STATES_WITHOUT_HEALTH_TIMER = new Set<BackendLifecycleState>([
  'idle', 'starting', 'restarting', 'stopping', 'stopped', 'failed', 'unavailable',
]);

/** States that must not have an active token. */
const STATES_WITHOUT_TOKEN = new Set<BackendLifecycleState>([
  'idle', 'stopped', 'unavailable',
]);

/** States that must not have an active client. */
const STATES_WITHOUT_CLIENT = new Set<BackendLifecycleState>([
  'idle', 'stopping', 'stopped', 'failed', 'unavailable',
]);

/** States that must not have an active child process. */
const STATES_WITHOUT_CHILD = new Set<BackendLifecycleState>([
  'idle', 'unavailable', 'stopped',
]);

/**
 * Run invariant checks against current lifecycle context.
 * Returns an array of violations (empty = all OK).
 */
export function checkInvariants(ctx: InvariantCheckContext): InvariantViolation[] {
  const violations: InvariantViolation[] = [];

  const fail = (id: string, msg: string) =>
    violations.push({ invariantId: id, message: msg, state: ctx.state });

  // Health timer should not exist in non-health states
  if (STATES_WITHOUT_HEALTH_TIMER.has(ctx.state) && ctx.hasHealthTimer) {
    fail('no-health-timer-outside-ready', `State ${ctx.state} must not have an active health timer`);
  }

  // Token should not exist in terminal states
  if (STATES_WITHOUT_TOKEN.has(ctx.state) && ctx.hasToken) {
    fail('no-token-in-stopped-state', `State ${ctx.state} must not have an active token`);
  }

  // Client should not exist after stop
  if (STATES_WITHOUT_CLIENT.has(ctx.state) && ctx.hasClient) {
    fail('no-client-in-stopped-state', `State ${ctx.state} must not have an active backend client`);
  }

  // No child in idle/unavailable/stopped
  if (STATES_WITHOUT_CHILD.has(ctx.state) && ctx.hasChild) {
    fail('no-child-in-unavailable', `State ${ctx.state} must not have an owned child process`);
  }

  // No start/restart after final quit
  if (ctx.isFinalQuit && (ctx.state === 'starting' || ctx.state === 'restarting')) {
    fail('no-start-after-quit', 'Cannot be in starting/restarting state after final quit');
  }

  // Status revision must be non-negative
  if (typeof ctx.statusRevision !== 'number' || ctx.statusRevision < 0 || !Number.isInteger(ctx.statusRevision)) {
    fail('valid-revision', 'Status revision must be a non-negative integer');
  }

  return violations;
}

/**
 * Assert invariants — throws if any violation is found.
 * Only throws the first violation to keep messages clean.
 */
export function assertInvariants(ctx: InvariantCheckContext): void {
  const violations = checkInvariants(ctx);
  if (violations.length > 0) {
    const first = violations[0]!;
    throw new Error(`Lifecycle invariant violated [${first.invariantId}]: ${first.message}`);
  }
}
