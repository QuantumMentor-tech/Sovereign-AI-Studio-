/**
 * backend-restart-budget.test.ts — Step 21
 */
import { describe, it, expect } from 'vitest';
import { BackendRestartBudget } from '../src/main/backend/backend-restart-budget.js';

describe('BackendRestartBudget', () => {
  it('canAutoRestart is true initially', () => {
    const b = new BackendRestartBudget(1);
    expect(b.canAutoRestart()).toBe(true);
  });

  it('consumeAutoRestart reduces budget', () => {
    const b = new BackendRestartBudget(1);
    b.consumeAutoRestart();
    expect(b.canAutoRestart()).toBe(false);
  });

  it('consumeAutoRestart throws when budget exhausted', () => {
    const b = new BackendRestartBudget(1);
    b.consumeAutoRestart();
    expect(() => b.consumeAutoRestart()).toThrow('backend_restart_limit_reached');
  });

  it('manual restart is always allowed', () => {
    const b = new BackendRestartBudget(1);
    b.consumeAutoRestart();
    expect(b.canManualRestart()).toBe(true);
  });

  it('automatic restart count is tracked', () => {
    const b = new BackendRestartBudget(2);
    b.consumeAutoRestart();
    expect(b.automaticUsed).toBe(1);
    b.consumeAutoRestart();
    expect(b.automaticUsed).toBe(2);
  });

  it('infinite restart is not possible within budget', () => {
    const b = new BackendRestartBudget(1);
    b.consumeAutoRestart();
    expect(b.canAutoRestart()).toBe(false);
    // Cannot loop
    expect(() => b.consumeAutoRestart()).toThrow();
  });

  it('limitReachedCode is the correct error code', () => {
    const b = new BackendRestartBudget(1);
    expect(b.limitReachedCode).toBe('backend_restart_limit_reached');
  });
});
