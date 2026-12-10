/**
 * Encrypted credential vault payload schema (Step 43).
 * Stored inside the OS-encrypted blob — never plaintext alongside the blob.
 */

export const VAULT_FORMAT_VERSION = 1;

export interface VaultCredentialEntry {
  credential_id: string;
  provider_id: string;
  display_label: string;
  secret_value: string;
  created_at: string;
  updated_at: string;
}

export interface CredentialVaultPayload {
  vault_version: number;
  vault_revision: number;
  credential_entries: VaultCredentialEntry[];
  created_at: string;
  updated_at: string;
}

export function createEmptyVaultPayload(nowIso: string): CredentialVaultPayload {
  return {
    vault_version: VAULT_FORMAT_VERSION,
    vault_revision: 1,
    credential_entries: [],
    created_at: nowIso,
    updated_at: nowIso,
  };
}

export function parseVaultPayload(rawJson: string): CredentialVaultPayload {
  const parsed = JSON.parse(rawJson) as Partial<CredentialVaultPayload>;
  if (
    !parsed ||
    parsed.vault_version !== VAULT_FORMAT_VERSION ||
    !Array.isArray(parsed.credential_entries)
  ) {
    throw new Error('Invalid credential vault payload format.');
  }
  return {
    vault_version: parsed.vault_version,
    vault_revision: typeof parsed.vault_revision === 'number' ? parsed.vault_revision : 1,
    credential_entries: parsed.credential_entries.filter(
      (e): e is VaultCredentialEntry =>
        Boolean(e) &&
        typeof e.credential_id === 'string' &&
        typeof e.provider_id === 'string' &&
        typeof e.secret_value === 'string'
    ),
    created_at: typeof parsed.created_at === 'string' ? parsed.created_at : new Date().toISOString(),
    updated_at: typeof parsed.updated_at === 'string' ? parsed.updated_at : new Date().toISOString(),
  };
}
