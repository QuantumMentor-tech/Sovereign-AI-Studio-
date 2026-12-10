/**
 * Main-process-owned encrypted credential vault (Step 43).
 * - Stores encrypted secrets in `provider-credentials.vault` via OS-backed safeStorage.
 * - Automatically falls back to in-memory session-only storage if persistent storage is unavailable
 *   or if Linux `basic_text` backend is detected.
 * - Never writes plaintext secrets to disk or returns secrets to renderer.
 */
import * as crypto from 'node:crypto';
import * as fs from 'node:fs/promises';
import * as path from 'node:path';

import type { SecureStorageStatus, StorageMode } from '../../shared/provider-credential-contracts';
import {
  createEmptyVaultPayload,
  parseVaultPayload,
  type CredentialVaultPayload,
  type VaultCredentialEntry,
} from './provider-credential-vault-format';
import type { ProviderSecureStorage } from './provider-secure-storage';
import { writeVaultAtomically } from './provider-vault-permissions';
import { quarantineCorruptVault } from './provider-vault-recovery';

export const VAULT_FILENAME = 'provider-credentials.vault';

export class ProviderCredentialVault {
  private readonly vaultPath: string;
  private readonly secureStorage: ProviderSecureStorage;
  private readonly sessionOnlyEntries = new Map<string, VaultCredentialEntry>();
  private corruptWarning: string | null = null;

  constructor(userDataDir: string, secureStorage: ProviderSecureStorage) {
    this.vaultPath = path.join(userDataDir, VAULT_FILENAME);
    this.secureStorage = secureStorage;
  }

  async getStorageStatus(): Promise<SecureStorageStatus> {
    const base = await this.secureStorage.getStatus();
    if (this.corruptWarning && !base.warningMessage) {
      return { ...base, warningMessage: this.corruptWarning };
    }
    return base;
  }

  async saveCredential(params: {
    providerId: string;
    displayLabel: string;
    secretValue: string;
    sessionOnly?: boolean;
  }): Promise<{ entry: VaultCredentialEntry; storageMode: StorageMode; warningMessage: string | null }> {
    const trimmed = params.secretValue.trim();
    if (!trimmed) {
      throw new Error('API key must not be empty.');
    }
    const status = await this.secureStorage.getStatus();
    const useSessionOnly = Boolean(params.sessionOnly) || !status.persistentStorageAllowed;
    const now = new Date().toISOString();

    if (useSessionOnly) {
      const existing = this.sessionOnlyEntries.get(params.providerId);
      const entry: VaultCredentialEntry = {
        credential_id: existing?.credential_id ?? `cred-${crypto.randomUUID()}`,
        provider_id: params.providerId,
        display_label: params.displayLabel.trim() || params.providerId,
        secret_value: trimmed,
        created_at: existing?.created_at ?? now,
        updated_at: now,
      };
      this.sessionOnlyEntries.set(params.providerId, entry);
      return {
        entry,
        storageMode: 'session-only',
        warningMessage:
          status.warningMessage ??
          'Saved in session-only memory. This key will be cleared when Sovereign AI Studio exits.',
      };
    }

    const payload = await this.loadOrInitPersistentVault();
    const existingIdx = payload.credential_entries.findIndex(
      (e) => e.provider_id === params.providerId
    );
    let entry: VaultCredentialEntry;
    if (existingIdx >= 0) {
      const prev = payload.credential_entries[existingIdx]!;
      entry = {
        credential_id: prev.credential_id,
        provider_id: prev.provider_id,
        display_label: params.displayLabel.trim() || prev.display_label,
        secret_value: trimmed,
        created_at: prev.created_at,
        updated_at: now,
      };
      payload.credential_entries[existingIdx] = entry;
    } else {
      entry = {
        credential_id: `cred-${crypto.randomUUID()}`,
        provider_id: params.providerId,
        display_label: params.displayLabel.trim() || params.providerId,
        secret_value: trimmed,
        created_at: now,
        updated_at: now,
      };
      payload.credential_entries.push(entry);
    }
    payload.vault_revision += 1;
    payload.updated_at = now;
    await this.writePersistentVault(payload);
    this.sessionOnlyEntries.delete(params.providerId);

    return {
      entry,
      storageMode: 'os-encrypted',
      warningMessage: null,
    };
  }

  async deleteCredential(providerId: string): Promise<boolean> {
    let removed = this.sessionOnlyEntries.delete(providerId);
    const status = await this.secureStorage.getStatus();
    if (status.persistentStorageAllowed) {
      const payload = await this.loadOrInitPersistentVault();
      const next = payload.credential_entries.filter((e) => e.provider_id !== providerId);
      if (next.length !== payload.credential_entries.length) {
        payload.credential_entries = next;
        payload.vault_revision += 1;
        payload.updated_at = new Date().toISOString();
        await this.writePersistentVault(payload);
        removed = true;
      }
    }
    return removed;
  }

  async getAllEntriesForActivation(): Promise<
    Array<{ entry: VaultCredentialEntry; storageMode: StorageMode }>
  > {
    const result: Array<{ entry: VaultCredentialEntry; storageMode: StorageMode }> = [];
    const status = await this.secureStorage.getStatus();
    if (status.persistentStorageAllowed) {
      const payload = await this.loadOrInitPersistentVault();
      for (const entry of payload.credential_entries) {
        result.push({ entry, storageMode: 'os-encrypted' });
      }
    }
    for (const entry of this.sessionOnlyEntries.values()) {
      result.push({ entry, storageMode: 'session-only' });
    }
    return result;
  }

  clearSessionOnlyEntries(): void {
    this.sessionOnlyEntries.clear();
  }

  private async loadOrInitPersistentVault(): Promise<CredentialVaultPayload> {
    try {
      const encrypted = await fs.readFile(this.vaultPath);
      const decrypted = await this.secureStorage.decrypt(encrypted);
      return parseVaultPayload(decrypted);
    } catch (err) {
      const code = (err as NodeJS.ErrnoException)?.code;
      if (code === 'ENOENT') {
        return createEmptyVaultPayload(new Date().toISOString());
      }
      // Corrupt or unreadable vault: quarantine safely without exposing secrets
      await quarantineCorruptVault(this.vaultPath).catch(() => null);
      this.corruptWarning =
        'Previous encrypted credential vault could not be decrypted and was quarantined. Please re-enter API keys.';
      return createEmptyVaultPayload(new Date().toISOString());
    }
  }

  private async writePersistentVault(payload: CredentialVaultPayload): Promise<void> {
    const json = JSON.stringify(payload);
    const encrypted = await this.secureStorage.encrypt(json);
    await writeVaultAtomically(this.vaultPath, encrypted);
  }
}
