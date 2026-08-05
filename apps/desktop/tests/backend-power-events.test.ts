/**
 * backend-power-events.test.ts — Step 21
 */
import { describe, it, expect, vi } from 'vitest';
import { BackendPowerEvents, createFakePowerAdapter } from '../src/main/backend/backend-power-events.js';

describe('BackendPowerEvents', () => {
  it('is not registered initially', () => {
    const adapter = createFakePowerAdapter();
    const pe = new BackendPowerEvents(adapter);
    expect(pe.isRegistered).toBe(false);
  });

  it('register attaches suspend and resume handlers', () => {
    const adapter = createFakePowerAdapter();
    const pe = new BackendPowerEvents(adapter);
    const onSuspend = vi.fn();
    const onResume = vi.fn();
    pe.register({ onSuspend, onResume });
    expect(pe.isRegistered).toBe(true);
  });

  it('suspend handler is called on suspend event', () => {
    const adapter = createFakePowerAdapter();
    const pe = new BackendPowerEvents(adapter);
    const onSuspend = vi.fn();
    pe.register({ onSuspend, onResume: vi.fn() });
    adapter.triggerSuspend();
    expect(onSuspend).toHaveBeenCalledOnce();
  });

  it('resume handler is called on resume event', () => {
    const adapter = createFakePowerAdapter();
    const pe = new BackendPowerEvents(adapter);
    const onResume = vi.fn();
    pe.register({ onSuspend: vi.fn(), onResume });
    adapter.triggerResume();
    expect(onResume).toHaveBeenCalledOnce();
  });

  it('register is idempotent — second call is ignored', () => {
    const adapter = createFakePowerAdapter();
    const pe = new BackendPowerEvents(adapter);
    const onSuspend1 = vi.fn();
    const onSuspend2 = vi.fn();
    pe.register({ onSuspend: onSuspend1, onResume: vi.fn() });
    pe.register({ onSuspend: onSuspend2, onResume: vi.fn() });
    adapter.triggerSuspend();
    expect(onSuspend1).toHaveBeenCalledOnce();
    expect(onSuspend2).not.toHaveBeenCalled();
  });

  it('dispose removes all listeners', () => {
    const adapter = createFakePowerAdapter();
    const pe = new BackendPowerEvents(adapter);
    const onSuspend = vi.fn();
    pe.register({ onSuspend, onResume: vi.fn() });
    pe.dispose();
    adapter.triggerSuspend();
    expect(onSuspend).not.toHaveBeenCalled();
    expect(pe.isRegistered).toBe(false);
  });

  it('dispose is idempotent', () => {
    const adapter = createFakePowerAdapter();
    const pe = new BackendPowerEvents(adapter);
    pe.register({ onSuspend: vi.fn(), onResume: vi.fn() });
    pe.dispose();
    expect(() => pe.dispose()).not.toThrow();
  });

  it('null adapter registers nothing safely', () => {
    // Create a power events instance with no adapter
    const pe = new BackendPowerEvents(undefined);
    expect(() => pe.register({ onSuspend: vi.fn(), onResume: vi.fn() })).not.toThrow();
    expect(pe.isRegistered).toBe(false);
  });
});
