/**
 * Authenticated main-process backend HTTP client — Step 20.
 * Uses Node http. Fixed host (127.0.0.1). Fixed paths. Fixed methods.
 * No redirect following. No proxies. No cookies. No renderer input.
 * Token applied internally.
 */
import * as http from 'node:http';
import type { BackendRuntimeMetadata } from '../../shared/backend-contracts.js';

/** Maximum allowed response body size (256 KiB). */
const MAX_RESPONSE_BYTES = 256 * 1024;

/** Default timeout for each request (3 seconds). */
const DEFAULT_TIMEOUT_MS = 3_000;
const READINESS_ATTEMPTS = 10;
const READINESS_RETRY_DELAY_MS = 50;

/** API paths (must match backend constants). */
const PATHS = {
  LIVENESS:  '/-/live',
  READINESS: '/api/v1/health/ready',
  METADATA:  '/api/v1/meta/runtime',
} as const;

export interface BackendClientConfig {
  readonly port: number;
  readonly token: string;
  readonly timeoutMs?: number;
}

interface RawJsonResult {
  status: number;
  body: unknown;
}

/**
 * Make a GET request using Node http.
 * Returns the parsed JSON body or throws a safe error.
 */
async function httpGet(
  port: number,
  path: string,
  headers: Record<string, string>,
  timeoutMs: number,
): Promise<RawJsonResult> {
  return new Promise<RawJsonResult>((resolve, reject) => {
    const req = http.request(
      {
        hostname: '127.0.0.1',
        port,
        path,
        method: 'GET',
        headers: {
          ...headers,
          'Accept': 'application/json',
          'Host': `127.0.0.1:${port}`,
        },
      },
      (res) => {
        if (res.statusCode === undefined) {
          req.destroy();
          reject(new Error('backend_readiness_failed'));
          return;
        }

        let body = '';
        let totalBytes = 0;

        res.on('data', (chunk: Buffer) => {
          totalBytes += chunk.length;
          if (totalBytes > MAX_RESPONSE_BYTES) {
            req.destroy();
            reject(new Error('backend_response_too_large'));
            return;
          }
          body += chunk.toString('utf8');
        });

        res.on('end', () => {
          try {
            const parsed: unknown = JSON.parse(body);
            resolve({ status: res.statusCode!, body: parsed });
          } catch {
            reject(new Error('backend_readiness_failed'));
          }
        });

        res.on('error', () => reject(new Error('backend_readiness_failed')));
      }
    );

    req.setTimeout(timeoutMs, () => {
      req.destroy();
      reject(new Error('backend_request_timeout'));
    });

    req.on('error', (err) => {
      // Map common errors to safe codes without leaking OS details
      const msg = err.message ?? '';
      if (msg.includes('ECONNREFUSED') || msg.includes('ENOENT')) {
        reject(new Error('backend_readiness_failed'));
      } else {
        reject(new Error('backend_request_timeout'));
      }
    });

    req.end();
  });
}

export class BackendClient {
  private readonly _port: number;
  private readonly _token: string;
  private readonly _timeoutMs: number;

  constructor(config: BackendClientConfig) {
    this._port = config.port;
    this._token = config.token;
    this._timeoutMs = config.timeoutMs ?? DEFAULT_TIMEOUT_MS;
  }

  /** Check the public liveness endpoint (no auth). */
  async checkLiveness(): Promise<boolean> {
    try {
      const result = await httpGet(this._port, PATHS.LIVENESS, {}, this._timeoutMs);
      return result.status === 200;
    } catch {
      return false;
    }
  }

  /** Check the authenticated readiness endpoint. Throws on failure. */
  async checkReadiness(): Promise<void> {
    for (let attempt = 1; attempt <= READINESS_ATTEMPTS; attempt += 1) {
      try {
        await this._checkReadinessOnce();
        return;
      } catch (error) {
        const isTransient = error instanceof Error && error.message === 'backend_readiness_failed';
        if (!isTransient || attempt === READINESS_ATTEMPTS) throw error;
        await new Promise(resolve => setTimeout(resolve, READINESS_RETRY_DELAY_MS));
      }
    }
  }

  private async _checkReadinessOnce(): Promise<void> {
    const result = await httpGet(
      this._port,
      PATHS.READINESS,
      { 'Authorization': `Bearer ${this._token}` },
      this._timeoutMs,
    );
    if (result.status === 401) throw new Error('backend_authentication_failed');
    if (result.status === 503) throw new Error('backend_readiness_failed');
    if (result.status !== 200) throw new Error('backend_readiness_failed');

    const body = result.body;
    if (typeof body !== 'object' || body === null) throw new Error('backend_readiness_failed');
    const b = body as Record<string, unknown>;
    if (b['status'] !== 'ready') throw new Error('backend_readiness_failed');
    if (b['service'] !== 'sovereign-backend') throw new Error('backend_service_mismatch');
    if (b['api_protocol_version'] !== '1.0') throw new Error('backend_start_protocol_mismatch');
  }

  /** Retrieve and validate authenticated runtime metadata. */
  async getRuntimeMetadata(): Promise<BackendRuntimeMetadata> {
    const result = await httpGet(
      this._port,
      PATHS.METADATA,
      { 'Authorization': `Bearer ${this._token}` },
      this._timeoutMs,
    );
    if (result.status !== 200) throw new Error('backend_metadata_invalid');

    const body = result.body;
    if (typeof body !== 'object' || body === null) throw new Error('backend_metadata_invalid');
    const b = body as Record<string, unknown>;

    if (typeof b['backend_version'] !== 'string') throw new Error('backend_metadata_invalid');
    if (b['api_protocol_version'] !== '1.0') throw new Error('backend_metadata_invalid');
    if (b['service'] !== 'sovereign-backend') throw new Error('backend_metadata_invalid');

    const caps = b['capabilities'];
    if (typeof caps !== 'object' || caps === null) throw new Error('backend_metadata_invalid');
    const c = caps as Record<string, unknown>;

    return {
      backendVersion: b['backend_version'] as string,
      apiProtocolVersion: b['api_protocol_version'] as string,
      service: b['service'] as string,
      capabilities: {
        database:  (c['database']  as string ?? 'not-configured') as import('../../shared/backend-contracts.js').BackendCapabilityState,
        models:    (c['models']    as string ?? 'not-configured') as import('../../shared/backend-contracts.js').BackendCapabilityState,
        providers: (c['providers'] as string ?? 'disabled')       as import('../../shared/backend-contracts.js').BackendCapabilityState,
        agents:    (c['agents']    as string ?? 'not-configured') as import('../../shared/backend-contracts.js').BackendCapabilityState,
        tools:     (c['tools']     as string ?? 'not-configured') as import('../../shared/backend-contracts.js').BackendCapabilityState,
        memory:    (c['memory']    as string ?? 'not-configured') as import('../../shared/backend-contracts.js').BackendCapabilityState,
      },
    };
  }
}
