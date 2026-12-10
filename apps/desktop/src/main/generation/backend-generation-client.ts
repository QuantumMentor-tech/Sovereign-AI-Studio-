/**
 * Backend streaming generation HTTP client — Step 36.
 * Main-process only. node:http. 127.0.0.1 loopback. Bearer auth. Size-limited.
 */
import * as http from 'node:http';
import type {
  GenerationSnapshot,
  GenerationStartRequest,
} from '../../shared/generation-contracts.js';

const MAX_RESPONSE_BYTES = 2 * 1024 * 1024;

export interface GenerationClientConfig {
  readonly port: number;
  readonly token: string;
}

function _req<T>(
  cfg: GenerationClientConfig,
  method: 'GET' | 'POST',
  path: string,
  body?: object,
): Promise<T> {
  return new Promise((resolve, reject) => {
    const payload = body !== undefined ? JSON.stringify(body) : undefined;
    const headers: Record<string, string | number> = {
      Authorization: `Bearer ${cfg.token}`,
      Host: '127.0.0.1',
    };
    if (payload !== undefined) {
      headers['Content-Type'] = 'application/json';
      headers['Content-Length'] = Buffer.byteLength(payload);
    }
    const req = http.request(
      { hostname: '127.0.0.1', port: cfg.port, path, method, headers },
      (res) => {
        let data = '';
        let bytes = 0;
        res.on('data', (chunk: Buffer) => {
          bytes += chunk.length;
          if (bytes > MAX_RESPONSE_BYTES) {
            req.destroy();
            reject(new Error('response_too_large'));
            return;
          }
          data += chunk.toString('utf8');
        });
        res.on('end', () => {
          try {
            if (res.statusCode && res.statusCode >= 400) {
              reject(new Error(`error_${res.statusCode}`));
            } else {
              resolve(JSON.parse(data) as T);
            }
          } catch {
            reject(new Error('parse_error'));
          }
        });
      },
    );
    req.on('error', () => reject(new Error('request_failed')));
    const t = setTimeout(() => {
      req.destroy();
      reject(new Error('timeout'));
    }, 30_000);
    req.on('close', () => clearTimeout(t));
    if (payload !== undefined) req.write(payload);
    req.end();
  });
}

export class BackendGenerationClient {
  constructor(private readonly _cfg: GenerationClientConfig) {}

  startStream(sessionId: string, body: GenerationStartRequest): Promise<GenerationSnapshot> {
    return _req<GenerationSnapshot>(
      this._cfg,
      'POST',
      `/api/v1/generation-sessions/${encodeURIComponent(sessionId)}/generate-stream`,
      body,
    );
  }

  getSnapshot(generationRunId: string): Promise<GenerationSnapshot> {
    return _req<GenerationSnapshot>(
      this._cfg,
      'GET',
      `/api/v1/generations/${encodeURIComponent(generationRunId)}`,
    );
  }

  cancel(generationRunId: string): Promise<GenerationSnapshot> {
    return _req<GenerationSnapshot>(
      this._cfg,
      'POST',
      `/api/v1/generations/${encodeURIComponent(generationRunId)}/cancel`,
    );
  }
}
