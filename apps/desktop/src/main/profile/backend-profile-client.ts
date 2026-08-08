/**
 * Authenticated backend profile/preferences HTTP client — Step 26.
 * Fixed paths only. No renderer-controlled URLs.
 */
import * as http from 'node:http';
import * as crypto from 'node:crypto';
import type { ProfileSnapshot, ProfileUpdateRequest } from '../../shared/profile-contracts.js';
import type { PreferencesSnapshot, PreferencesPatchRequest } from '../../shared/preferences-contracts.js';

const MAX_RESPONSE_BYTES = 64 * 1024;
const TIMEOUT_MS = 8_000;

const PATHS = {
  PROFILE:     '/api/v1/profile',
  PREFERENCES: '/api/v1/preferences',
} as const;

async function httpRequest(
  port: number,
  token: string,
  method: string,
  path: string,
  body?: unknown,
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
        let data = '';
        let total = 0;
        res.on('data', (chunk: Buffer) => {
          total += chunk.length;
          if (total > MAX_RESPONSE_BYTES) { req.destroy(); reject(new Error('backend_response_too_large')); return; }
          data += chunk.toString('utf8');
        });
        res.on('end', () => {
          try { resolve({ status: res.statusCode ?? 0, data: JSON.parse(data) }); }
          catch { reject(new Error('backend_response_invalid')); }
        });
        res.on('error', () => reject(new Error('backend_request_failed')));
      }
    );
    req.setTimeout(TIMEOUT_MS, () => { req.destroy(); reject(new Error('backend_request_timeout')); });
    req.on('error', () => reject(new Error('backend_request_failed')));
    if (payload !== undefined) req.write(payload);
    req.end();
  });
}

export class BackendProfileClient {
  constructor(
    private readonly _port: number,
    private readonly _token: string,
  ) {}

  async getProfile(): Promise<ProfileSnapshot> {
    const { status, data } = await httpRequest(this._port, this._token, 'GET', PATHS.PROFILE);
    if (status !== 200) throw new Error(`profile_fetch_failed_${status}`);
    return data as ProfileSnapshot;
  }

  async updateProfile(req: ProfileUpdateRequest): Promise<{ snapshot: ProfileSnapshot; conflict: boolean }> {
    const { status, data } = await httpRequest(this._port, this._token, 'PUT', PATHS.PROFILE, req);
    if (status === 409) return { snapshot: (data as { current?: ProfileSnapshot }).current ?? data as ProfileSnapshot, conflict: true };
    if (status !== 200) throw new Error(`profile_update_failed_${status}`);
    return { snapshot: data as ProfileSnapshot, conflict: false };
  }

  async getPreferences(): Promise<PreferencesSnapshot> {
    const { status, data } = await httpRequest(this._port, this._token, 'GET', PATHS.PREFERENCES);
    if (status !== 200) throw new Error(`preferences_fetch_failed_${status}`);
    return data as PreferencesSnapshot;
  }

  async updatePreferences(req: PreferencesPatchRequest): Promise<{ snapshot: PreferencesSnapshot; conflict: boolean }> {
    const { status, data } = await httpRequest(this._port, this._token, 'PATCH', PATHS.PREFERENCES, req);
    if (status === 409) return { snapshot: (data as { current?: PreferencesSnapshot }).current ?? data as PreferencesSnapshot, conflict: true };
    if (status !== 200) throw new Error(`preferences_update_failed_${status}`);
    return { snapshot: data as PreferencesSnapshot, conflict: false };
  }

  static fromBackendClient(client: import('../backend/backend-client.js').BackendClient): BackendProfileClient {
    return new BackendProfileClient(
      (client as unknown as { _port: number })._port,
      (client as unknown as { _token: string })._token,
    );
  }
}
