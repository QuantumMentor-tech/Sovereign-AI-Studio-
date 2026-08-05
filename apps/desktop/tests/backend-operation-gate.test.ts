/**
 * backend-operation-gate.test.ts — Step 21
 */
import { describe, it, expect } from 'vitest';
import { BackendOperationGate } from '../src/main/backend/backend-operation-gate.js';

describe('BackendOperationGate', () => {
  it('is not active initially', () => {
    const gate = new BackendOperationGate();
    expect(gate.isActive).toBe(false);
  });

  it('isFinalQuitRequested is false initially', () => {
    const gate = new BackendOperationGate();
    expect(gate.isFinalQuitRequested).toBe(false);
  });

  it('requestFinalQuit sets the flag', () => {
    const gate = new BackendOperationGate();
    gate.requestFinalQuit();
    expect(gate.isFinalQuitRequested).toBe(true);
  });

  it('runExclusive runs the operation', async () => {
    const gate = new BackendOperationGate();
    let ran = false;
    await gate.runExclusive('start', async () => { ran = true; });
    expect(ran).toBe(true);
  });

  it('runExclusive returns operation result', async () => {
    const gate = new BackendOperationGate();
    const result = await gate.runExclusive('start', async () => 42);
    expect(result).toBe(42);
  });

  it('runExclusive blocks start after final quit', async () => {
    const gate = new BackendOperationGate();
    gate.requestFinalQuit();
    await expect(gate.runExclusive('start', async () => {})).rejects.toThrow();
  });

  it('stop operation is allowed after final quit', async () => {
    const gate = new BackendOperationGate();
    gate.requestFinalQuit();
    let ran = false;
    await gate.runExclusive('stop', async () => { ran = true; });
    expect(ran).toBe(true);
  });

  it('health-check bypasses serialization gate', async () => {
    const gate = new BackendOperationGate();
    let ran = false;
    await gate.runExclusive('health-check', async () => { ran = true; });
    expect(ran).toBe(true);
  });

  it('getActiveOperation returns operation name while running', async () => {
    const gate = new BackendOperationGate();
    let activeOp: string | null = null;
    await gate.runExclusive('start', async () => {
      activeOp = gate.getActiveOperation();
    });
    expect(activeOp).toBe('start');
  });

  it('getActiveOperation returns null after completion', async () => {
    const gate = new BackendOperationGate();
    await gate.runExclusive('start', async () => {});
    expect(gate.getActiveOperation()).toBeNull();
  });

  it('error in operation does not permanently lock gate', async () => {
    const gate = new BackendOperationGate();
    await expect(gate.runExclusive('start', async () => { throw new Error('test'); })).rejects.toThrow('test');
    // Gate should be available again
    let ran = false;
    await gate.runExclusive('restart', async () => { ran = true; });
    expect(ran).toBe(true);
  });
});
