/**
 * Electron-main HTTP client for compatible providers — Step 42.
 */
import type {
  CompatibleProviderCreateRequest,
  CompatibleProviderRecord,
  CompatibleProviderUpdateRequest,
} from '../../shared/compatible-provider-contracts.js';
import type { NormalizedProviderModel } from '../../shared/provider-contracts.js';
import type { BackendConnectionConfig } from './backend-provider-client.js';

export class BackendCompatibleProviderClient {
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

  async list(includeArchived = false): Promise<{ compatible_providers: CompatibleProviderRecord[] }> {
    return this.request('GET', `/api/v1/compatible-providers?include_archived=${includeArchived}`);
  }

  async create(body: CompatibleProviderCreateRequest): Promise<{ compatible_provider: CompatibleProviderRecord }> {
    return this.request('POST', '/api/v1/compatible-providers', body);
  }

  async get(id: string): Promise<{ compatible_provider: CompatibleProviderRecord }> {
    return this.request('GET', `/api/v1/compatible-providers/${encodeURIComponent(id)}`);
  }

  async update(
    id: string,
    body: CompatibleProviderUpdateRequest,
  ): Promise<{ compatible_provider: CompatibleProviderRecord }> {
    return this.request('PATCH', `/api/v1/compatible-providers/${encodeURIComponent(id)}`, body);
  }

  async archive(id: string): Promise<{ compatible_provider: CompatibleProviderRecord }> {
    return this.request('POST', `/api/v1/compatible-providers/${encodeURIComponent(id)}/archive`);
  }

  async restore(id: string): Promise<{ compatible_provider: CompatibleProviderRecord }> {
    return this.request('POST', `/api/v1/compatible-providers/${encodeURIComponent(id)}/restore`);
  }

  async setCredential(
    id: string,
    credential: string | null,
  ): Promise<{ compatible_provider: CompatibleProviderRecord }> {
    return this.request('POST', `/api/v1/compatible-providers/${encodeURIComponent(id)}/credential`, { credential });
  }

  async testConnection(id: string): Promise<{ compatible_provider: CompatibleProviderRecord }> {
    return this.request('POST', `/api/v1/compatible-providers/${encodeURIComponent(id)}/test`);
  }

  async refreshModels(id: string): Promise<{ models: NormalizedProviderModel[] }> {
    return this.request('POST', `/api/v1/compatible-providers/${encodeURIComponent(id)}/models/refresh`);
  }

  async setAllowlist(
    id: string,
    enabledModelIds: string[],
  ): Promise<{ compatible_provider: CompatibleProviderRecord }> {
    return this.request('PUT', `/api/v1/compatible-providers/${encodeURIComponent(id)}/allowlist`, {
      enabled_model_ids: enabledModelIds,
    });
  }
}
