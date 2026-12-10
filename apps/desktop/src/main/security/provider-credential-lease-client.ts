/**
 * Electron-main client for backend internal credential lease activation (Step 43).
 * Never exposed to renderer or preload.
 */
import type {
  ProviderCredentialMetadata,
  StorageMode,
} from '../../shared/provider-credential-contracts';

export interface BackendConnectionConfig {
  port: number;
  token: string;
}

export interface ActivateLeaseResponse {
  metadata: ProviderCredentialMetadata;
  lease: {
    lease_id: string;
    credential_id: string;
    provider_id: string;
    issued_at: string;
    expires_at: string;
    revoked: boolean;
  };
}

export class ProviderCredentialLeaseClient {
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(getConfig: () => BackendConnectionConfig | null) {
    this.getConfig = getConfig;
  }

  async activateLease(params: {
    providerId: string;
    secretValue: string;
    displayLabel: string;
    storageMode: StorageMode;
    credentialId?: string;
    ttlSeconds?: number;
  }): Promise<ActivateLeaseResponse> {
    const cfg = this.getConfig();
    if (!cfg) {
      throw new Error('Backend is not ready.');
    }
    const res = await fetch(`http://127.0.0.1:${cfg.port}/api/v1/internal/provider-credentials/activate`, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${cfg.token}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        provider_id: params.providerId,
        secret_value: params.secretValue,
        display_label: params.displayLabel,
        storage_mode: params.storageMode,
        credential_id: params.credentialId ?? null,
        ttl_seconds: params.ttlSeconds ?? null,
      }),
    });
    if (!res.ok) {
      const text = await res.text().catch(() => '');
      throw new Error(`Credential lease activation failed (${res.status}): ${text}`);
    }
    return (await res.json()) as ActivateLeaseResponse;
  }

  async revokeLease(leaseId: string): Promise<boolean> {
    const cfg = this.getConfig();
    if (!cfg) return false;
    const res = await fetch(
      `http://127.0.0.1:${cfg.port}/api/v1/internal/provider-credentials/${encodeURIComponent(leaseId)}`,
      {
        method: 'DELETE',
        headers: { Authorization: `Bearer ${cfg.token}` },
      }
    );
    if (!res.ok) return false;
    const data = (await res.json()) as { revoked?: boolean };
    return Boolean(data.revoked);
  }
}
