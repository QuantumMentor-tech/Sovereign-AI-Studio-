/**
 * backend-listener-cleanup.test.ts — Step 21
 */
import { describe, it, expect, vi } from 'vitest';
import { BackendPowerEvents, createFakePowerAdapter } from '../src/main/backend/backend-power-events.js';
import { BackendStatusStore } from '../src/main/backend/backend-status-store.js';

describe('Listener cleanup', () => {
  it('power event listeners are removed after dispose', () => {
    const adapter = createFakePowerAdapter();
    const pe = new BackendPowerEvents(adapter);
    const onSuspend = vi.fn();
    pe.register({ onSuspend, onResume: vi.fn() });
    pe.dispose();

    adapter.triggerSuspend();
    expect(onSuspend).not.toHaveBeenCalled();
  });

  it('status store listeners can be removed', () => {
    const store = new BackendStatusStore();
    const listener = vi.fn();
    store.on('status-changed', listener);
    store.off('status-changed', listener);
    store.transition('starting');
    expect(listener).not.toHaveBeenCalled();
  });

  it('power events re-registration after dispose is safe', () => {
    const adapter = createFakePowerAdapter();
    const pe = new BackendPowerEvents(adapter);
    pe.register({ onSuspend: vi.fn(), onResume: vi.fn() });
    pe.dispose();
    // Second register after dispose should work
    const onSuspend2 = vi.fn();
    pe.register({ onSuspend: onSuspend2, onResume: vi.fn() });
    adapter.triggerSuspend();
    expect(onSuspend2).toHaveBeenCalledOnce();
  });

  it('duplicate suspend/resume handlers do not accumulate', () => {
    const adapter = createFakePowerAdapter();
    const pe = new BackendPowerEvents(adapter);
    const onSuspend = vi.fn();
    pe.register({ onSuspend, onResume: vi.fn() });
    pe.register({ onSuspend, onResume: vi.fn() }); // duplicate — ignored
    adapter.triggerSuspend();
    expect(onSuspend).toHaveBeenCalledTimes(1); // Only once
  });
});
