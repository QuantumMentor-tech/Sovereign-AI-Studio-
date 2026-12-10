/**
 * Coordinates the main-process encrypted vault and backend lease activation/rehydration (Step 43).
 */
import type {
  ProviderCredentialMetadata,
  SaveProviderCredentialInput,
  SaveProviderCredentialResult,
  SecureStorageStatus,
} from '../../shared/provider-credential-contracts';
import type { BackendConnectionConfig } from './provider-credential-lease-client';
import { ProviderCredentialLeaseClient } from './provider-credential-lease-client';
import type { ProviderCredentialVault } from './provider-credential-vault';

export class ProviderCredentialService {
  private readonly vault: ProviderCredentialVault;
  private readonly leaseClient: ProviderCredentialLeaseClient;
  private readonly getConfig: () => BackendConnectionConfig | null;

  constructor(
    vault: ProviderCredentialVault,
    getConfig: () => BackendConnectionConfig | null
  ) {
    this.vault = vault;
    this.getConfig = getConfig;
    this.leaseClient = new ProviderCredentialLeaseClient(getConfig);
  }

  getStorageStatus(): Promise<SecureStorageStatus> {
    return this.vault.getStorageStatus();
  }

  async saveAndActivateCredential(
    input: SaveProviderCredentialInput
  ): Promise<SaveProviderCredentialResult> {
    const saved = await this.vault.saveCredential({
      providerId: input.providerId,
      displayLabel: input.displayLabel,
      secretValue: input.secretValue,
      ...(input.sessionOnly !== undefined ? { sessionOnly: input.sessionOnly } : {}),
    });
    const activated = await this.leaseClient.activateLease({
      providerId: saved.entry.provider_id,
      secretValue: saved.entry.secret_value,
      displayLabel: saved.entry.display_label,
      storageMode: saved.storageMode,
      credentialId: saved.entry.credential_id,
    });
    return {
      metadata: activated.metadata,
      storageMode: saved.storageMode,
      leaseExpiresAt: activated.lease.expires_at,
      warningMessage: saved.warningMessage,
    };
  }

  async rehydrateAll(): Promise<{ activatedCount: number }> {
    const entries = await this.vault.getAllEntriesForActivation();
    let count = 0;
    for (const item of entries) {
      await this.leaseClient.activateLease({
        providerId: item.entry.provider_id,
        secretValue: item.entry.secret_value,
        displayLabel: item.entry.display_label,
        storageMode: item.storageMode,
        credentialId: item.entry.credential_id,
      });
      count += 1;
    }
    return { activatedCount: count };
  }

  async listMetadata(): Promise<ProviderCredentialMetadata[]> {
    const cfg = this.getConfig();
    if (!cfg) return [];
    const res = await fetch(`http://127.0.0.1:${cfg.port}/api/v1/provider-credentials/metadata`, {
      headers: { Authorization: `Bearer ${cfg.token}` },
    });
    if (!res.ok) {
      throw new Error(`Failed to list credential metadata (${res.status})`);
    }
    const data = (await res.json()) as { items?: ProviderCredentialMetadata[] };
    return data.items ?? [];
  }

  async revokeCredential(providerId: string): Promise<boolean> {
    const cfg = this.getConfig();
    if (!cfg) return false;
    const res = await fetch(
      `http://127.0.0.1:${cfg.port}/api/v1/provider-credentials/${encodeURIComponent(providerId)}/revoke`,
      {
        method: 'POST',
        headers: { Authorization: `Bearer ${cfg.token}` },
      }
    );
    if (!res.ok) return false;
    const data = (await res.json()) as { revoked?: boolean };
    return Boolean(data.revoked);
  }

  async deleteCredential(providerId: string): Promise<boolean> {
    await this.vault.deleteCredential(providerId);
    const cfg = this.getConfig();
    if (!cfg) return true;
    const res = await fetch(
      `http://127.0.0.1:${cfg.port}/api/v1/provider-credentials/${encodeURIComponent(providerId)}`,
      {
        method: 'DELETE',
        headers: { Authorization: `Bearer ${cfg.token}` },
      }
    );
    if (!res.ok) return false;
    const data = (await res.json()) as { deleted?: boolean };
    return Boolean(data.deleted);
  }
}
