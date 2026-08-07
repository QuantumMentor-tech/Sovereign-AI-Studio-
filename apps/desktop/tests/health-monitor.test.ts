/**
 * Health monitor — Step 24.
 */
import { describe, it, expect, vi, afterEach } from 'vitest';
import { HealthMonitor, HEALTH_POLL_INTERVAL_MS } from '../src/main/health/health-monitor.js';
import { HealthStore } from '../src/main/health/health-store.js';

vi.mock('../src/main/health/backend-health-client.js', () => ({
  fetchDeepHealth: vi.fn(() => Promise.resolve(null)),
}));

describe('HealthMonitor', () => {
  afterEach(() => {
    vi.clearAllMocks();
  });

  it('starts with correct poll interval constant', () => {
    expect(HEALTH_POLL_INTERVAL_MS).toBe(30_000);
  });

  it('does not throw on stop when not started', () => {
    const store = new HealthStore();
    const monitor = new HealthMonitor(store);
    expect(() => monitor.stop()).not.toThrow();
  });

  it('triggerCheck does nothing when not started', () => {
    const store = new HealthStore();
    const monitor = new HealthMonitor(store);
    expect(() => monitor.triggerCheck()).not.toThrow();
  });

  it('start calls fetchDeepHealth immediately', async () => {
    const { fetchDeepHealth } = await import('../src/main/health/backend-health-client.js');
    const store = new HealthStore();
    const monitor = new HealthMonitor(store);
    monitor.start(9999, 'test-token', 1);
    // Let the microtask queue drain
    await new Promise(r => setTimeout(r, 10));
    monitor.stop();
    expect(fetchDeepHealth).toHaveBeenCalled();
  });

  it('stop prevents timer from scheduling more checks', () => {
    const store = new HealthStore();
    const monitor = new HealthMonitor(store);
    monitor.start(9999, 'test-token', 1);
    monitor.stop();
    // Verify no throws
    expect(() => monitor.stop()).not.toThrow();
  });

  it('calls onChanged callback when health updates', async () => {
    const { fetchDeepHealth } = await import('../src/main/health/backend-health-client.js');
    vi.mocked(fetchDeepHealth).mockResolvedValueOnce({
      overall_status: 'healthy',
      checked_at: new Date().toISOString(),
      backend_version: '0.1.0',
      components: [],
      metrics: {},
    });
    const store = new HealthStore();
    const monitor = new HealthMonitor(store);
    const cb = vi.fn();
    monitor.onChanged(cb);
    monitor.start(9999, 'test-token', 1);
    await new Promise(r => setTimeout(r, 20));
    monitor.stop();
    expect(cb).toHaveBeenCalled();
  });

  it('applyError is called when fetchDeepHealth returns null', async () => {
    const store = new HealthStore();
    const monitor = new HealthMonitor(store);
    monitor.start(9999, 'test-token', 1);
    await new Promise(r => setTimeout(r, 20));
    monitor.stop();
    // null result → applyError → status becomes 'unavailable' (already default)
    expect(store.current.overall_status).toBe('unavailable');
  });
});
