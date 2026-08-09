/**
 * Backend registry HTTP client — Step 28.
 * Fixed paths. No renderer-controlled URLs. Injects source paths from tokens.
 */
import * as http from 'node:http';
import * as crypto from 'node:crypto';
import type {
  RegistryEntityKind, RegistryListQuery,
  ModelSnapshot, DatasetSnapshot, ArtifactSnapshot, RegistryListResponse,
} from '../../shared/registry-contracts.js';

const MAX_RESPONSE_BYTES = 256 * 1024;
const TIMEOUT_MS = 10_000;
const BASE = '/api/v1/registry';

async function httpReq(
  port: number, token: string, method: string, path: string, body?: unknown,
): Promise<{ status: number; data: unknown }> {
  return new Promise((resolve, reject) => {
    const payload = body !== undefined ? JSON.stringify(body) : undefined;
    const headers: Record<string, string> = {
      'Authorization': `Bearer ${token}`,
      'Accept': 'application/json',
      'Host': `127.0.0.1:${port}`,
      'X-Request-ID': crypto.randomUUID(),
    };
    if (payload !== undefined) {
      headers['Content-Type'] = 'application/json';
      headers['Content-Length'] = String(Buffer.byteLength(payload));
    }
    const req = http.request(
      { hostname: '127.0.0.1', port, path, method, headers },
      (res) => {
        let data = ''; let total = 0;
        res.on('data', (c: Buffer) => {
          total += c.length;
          if (total > MAX_RESPONSE_BYTES) { req.destroy(); reject(new Error('response_too_large')); return; }
          data += c.toString('utf8');
        });
        res.on('end', () => {
          try { resolve({ status: res.statusCode ?? 0, data: JSON.parse(data) }); }
          catch { reject(new Error('response_invalid')); }
        });
        res.on('error', () => reject(new Error('request_failed')));
      }
    );
    req.setTimeout(TIMEOUT_MS, () => { req.destroy(); reject(new Error('request_timeout')); });
    req.on('error', () => reject(new Error('request_failed')));
    if (payload !== undefined) req.write(payload);
    req.end();
  });
}

function pluralKind(kind: RegistryEntityKind): string {
  return kind === 'artifact' ? 'artifacts' : kind === 'dataset' ? 'datasets' : 'models';
}

export class BackendRegistryClient {
  constructor(private readonly _port: number, private readonly _token: string) {}

  async list(kind: RegistryEntityKind, query: RegistryListQuery): Promise<RegistryListResponse<unknown>> {
    const qs = new URLSearchParams({ project_id: query.project_id });
    if (query.status) qs.set('status', query.status);
    if (query.q) qs.set('q', query.q);
    if (query.limit) qs.set('limit', String(query.limit));
    const { status, data } = await httpReq(this._port, this._token, 'GET', `${BASE}/${pluralKind(kind)}?${qs}`);
    if (status !== 200) throw new Error(`registry_list_failed_${status}`);
    const d = data as Record<string, unknown>;
    const key = pluralKind(kind);
    return { items: (d[key] ?? []) as unknown[], count: d['count'] as number ?? 0 };
  }

  async create(kind: RegistryEntityKind, body: unknown): Promise<unknown> {
    const { status, data } = await httpReq(this._port, this._token, 'POST', `${BASE}/${pluralKind(kind)}`, body);
    if (status !== 201) throw new Error(`registry_create_failed_${status}`);
    return data;
  }

  async get(kind: RegistryEntityKind, id: string): Promise<unknown | null> {
    const { status, data } = await httpReq(this._port, this._token, 'GET', `${BASE}/${pluralKind(kind)}/${encodeURIComponent(id)}`);
    if (status === 404) return null;
    if (status !== 200) throw new Error(`registry_get_failed_${status}`);
    return data;
  }

  async update(kind: RegistryEntityKind, id: string, body: unknown): Promise<{ data: unknown; conflict: boolean }> {
    const { status, data } = await httpReq(this._port, this._token, 'PATCH', `${BASE}/${pluralKind(kind)}/${encodeURIComponent(id)}`, body);
    if (status === 409) return { data, conflict: true };
    if (status !== 200) throw new Error(`registry_update_failed_${status}`);
    return { data, conflict: false };
  }

  async changeStatus(kind: RegistryEntityKind, id: string, operation: 'archive' | 'restore', expected_revision: number): Promise<{ data: unknown; conflict: boolean }> {
    const { status, data } = await httpReq(this._port, this._token, 'POST', `${BASE}/${pluralKind(kind)}/${encodeURIComponent(id)}/${operation}`, { expected_revision });
    if (status === 409) return { data, conflict: true };
    if (status !== 200) throw new Error(`registry_status_failed_${status}`);
    return { data, conflict: false };
  }

  async refresh(kind: RegistryEntityKind, id: string): Promise<unknown> {
    const { status, data } = await httpReq(this._port, this._token, 'POST', `${BASE}/${pluralKind(kind)}/${encodeURIComponent(id)}/refresh`);
    if (status !== 200) throw new Error(`registry_refresh_failed_${status}`);
    return data;
  }

  static fromBackendClient(client: import('../backend/backend-client.js').BackendClient): BackendRegistryClient {
    return new BackendRegistryClient(
      (client as unknown as { _port: number })._port,
      (client as unknown as { _token: string })._token,
    );
  }
}
