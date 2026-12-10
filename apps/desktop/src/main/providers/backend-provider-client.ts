/**
 * Electron-main HTTP client for unified external LLM provider APIs — Step 38.
 * Backend token remains Electron-main-only. Credentials are never returned to renderer.
 */
import type {
  NormalizedProviderModel,
  ProviderGenerateRequestInput,
  ProviderGenerateResponse,
  ProviderProbeResult,
  ProviderRecord,
  ProviderUsageRecord,
} from '../../shared/provider-contracts.js';

export interface BackendConnectionConfig {
  port: number;
  token: string;
}

export class BackendProviderClient {
  private readonly baseUrl: string;
  private readonly token: string;

  constructor(config: BackendConnectionConfig) {
    this.baseUrl = `http://127.0.0.1:${config.port}`;
    this.token = config.token;
  }

  private async request<T>(method: string, path: string, body?: unknown): Promise<T> {
    const res = await fetch(`${this.baseUrl}${path}`, {
      method,
      headers: {
        Authorization: `Bearer ${this.token}`,
        ...(body !== undefined ? { 'Content-Type': 'application/json' } : {}),
      },
      ...(body !== undefined ? { body: JSON.stringify(body) } : {}),
    });
    if (!res.ok) {
      let msg = `http_${res.status}`;
      try {
        const errBody = (await res.json()) as { detail?: { message?: string } };
        if (errBody?.detail?.message) msg = errBody.detail.message;
      } catch {
        // Ignore parse failures
      }
      throw new Error(msg);
    }
    return (await res.json()) as T;
  }

  async listProviders(): Promise<{ providers: ProviderRecord[] }> {
    return this.request('GET', '/api/v1/providers');
  }

  async setEnabled(providerId: string, enabled: boolean): Promise<{ provider: ProviderRecord }> {
    return this.request('POST', `/api/v1/providers/${encodeURIComponent(providerId)}/enable`, { enabled });
  }

  async setCredential(providerId: string, credential: string | null): Promise<{ provider: ProviderRecord }> {
    return this.request('POST', `/api/v1/providers/${encodeURIComponent(providerId)}/credential`, { credential });
  }

  async probeProvider(providerId: string): Promise<{ probe: ProviderProbeResult }> {
    return this.request('POST', `/api/v1/providers/${encodeURIComponent(providerId)}/probe`);
  }

  async listModels(providerId: string): Promise<{ models: NormalizedProviderModel[] }> {
    return this.request('GET', `/api/v1/providers/${encodeURIComponent(providerId)}/models`);
  }

  async refreshModels(providerId: string): Promise<{ models: NormalizedProviderModel[] }> {
    return this.request('POST', `/api/v1/providers/${encodeURIComponent(providerId)}/models/refresh`);
  }

  async generate(
    providerId: string,
    payload: ProviderGenerateRequestInput,
  ): Promise<{ response: ProviderGenerateResponse }> {
    return this.request('POST', `/api/v1/providers/${encodeURIComponent(providerId)}/generate`, payload);
  }

  async cancel(providerId: string, requestId: string): Promise<{ cancelled: boolean }> {
    return this.request(
      'POST',
      `/api/v1/providers/${encodeURIComponent(providerId)}/generate/cancel/${encodeURIComponent(requestId)}`,
    );
  }

  async listUsage(providerId?: string, limit = 50): Promise<{ usage: ProviderUsageRecord[] }> {
    const params = new URLSearchParams();
    if (providerId) params.set('provider_id', providerId);
    params.set('limit', String(limit));
    return this.request('GET', `/api/v1/providers/usage?${params.toString()}`);
  }
}
