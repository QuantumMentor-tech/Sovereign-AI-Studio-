/**
 * Authenticated deep-health client for Electron main — Step 24.
 * Fixed path only. No renderer-controlled URL. 5s timeout.
 */
import * as http from 'node:http';
import * as crypto from 'node:crypto';
import type { ComponentHealthSnapshot, SafeHealthMetrics, HealthStatus } from '../../shared/health-contracts.js';

const DEEP_HEALTH_PATH = '/api/v1/health/details';
const TIMEOUT_MS = 5_000;
const MAX_RESPONSE_BYTES = 64 * 1024;

export interface RawDeepHealth {
  readonly overall_status: HealthStatus;
  readonly checked_at: string;
  readonly backend_version: string;
  readonly components: readonly ComponentHealthSnapshot[];
  readonly metrics: SafeHealthMetrics;
}

/** Fetch the deep health endpoint. Returns null on any failure. */
export async function fetchDeepHealth(port: number, token: string): Promise<RawDeepHealth | null> {
  return new Promise<RawDeepHealth | null>((resolve) => {
    const req = http.request(
      {
        hostname: '127.0.0.1',
        port,
        path: DEEP_HEALTH_PATH,
        method: 'GET',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Accept': 'application/json',
          'Host': `127.0.0.1:${port}`,
          'X-Request-ID': crypto.randomUUID(),
        },
      },
      (res) => {
        if (res.statusCode !== 200) { res.destroy(); resolve(null); return; }
        let body = '';
        let total = 0;
        res.on('data', (chunk: Buffer) => {
          total += chunk.length;
          if (total > MAX_RESPONSE_BYTES) { req.destroy(); resolve(null); return; }
          body += chunk.toString('utf8');
        });
        res.on('end', () => {
          try {
            const parsed = JSON.parse(body) as RawDeepHealth;
            if (typeof parsed.overall_status !== 'string') { resolve(null); return; }
            resolve(parsed);
          } catch { resolve(null); }
        });
        res.on('error', () => resolve(null));
      }
    );
    req.setTimeout(TIMEOUT_MS, () => { req.destroy(); resolve(null); });
    req.on('error', () => resolve(null));
    req.end();
  });
}
