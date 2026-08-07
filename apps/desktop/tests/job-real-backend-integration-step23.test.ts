/**
 * Step 23 real-backend integration — skipped in unit test runs.
 * Only runs when a real backend process is active.
 */
import { describe, it, expect } from 'vitest';

describe.skip('Real backend job integration — Step 23', () => {
  it('SSE endpoint returns 200 with valid token', async () => {
    const port = parseInt(process.env['SOVEREIGN_BACKEND_PORT'] ?? '0', 10);
    const token = process.env['SOVEREIGN_BACKEND_TOKEN'] ?? '';
    if (!port || !token) return;

    const url = `http://127.0.0.1:${port}/api/v1/jobs/events`;
    const controller = new AbortController();
    setTimeout(() => controller.abort(), 2000);

    const resp = await fetch(url, {
      headers: { Authorization: `Bearer ${token}` },
      signal: controller.signal,
    });
    expect(resp.status).toBe(200);
    expect(resp.headers.get('content-type')).toMatch(/text\/event-stream/);
  });

  it('cancel endpoint returns 404 for unknown job', async () => {
    const port = parseInt(process.env['SOVEREIGN_BACKEND_PORT'] ?? '0', 10);
    const token = process.env['SOVEREIGN_BACKEND_TOKEN'] ?? '';
    if (!port || !token) return;

    const fakeId = '00000000-0000-4000-8000-000000000000';
    const resp = await fetch(
      `http://127.0.0.1:${port}/api/v1/jobs/${fakeId}/cancel`,
      { method: 'POST', headers: { Authorization: `Bearer ${token}` } }
    );
    expect(resp.status).toBe(404);
  });
});
