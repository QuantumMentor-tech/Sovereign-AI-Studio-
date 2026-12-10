/**
 * Shared provider credential contracts (Step 43).
 * Renderer receives ONLY non-secret metadata. Never secrets, blobs, prefixes, suffixes, or vault paths.
 */

export type CredentialState =
  | 'missing'
  | 'configured-persistent'
  | 'configured-session-only'
  | 'invalid'
  | 'revoked'
  | 'disabled';

export type StorageMode = 'os-encrypted' | 'session-only';

export type SecureStorageBackend =
  | 'dpapi'
  | 'keychain'
  | 'gnome_libsecret'
  | 'kwallet'
  | 'kwallet5'
  | 'kwallet6'
  | 'basic_text'
  | 'unknown'
  | 'unavailable';

export interface SecureStorageStatus {
  encryptionAvailable: boolean;
  asyncAvailable: boolean;
  selectedBackend: SecureStorageBackend;
  persistentStorageAllowed: boolean;
  fallbackMode: StorageMode;
  warningMessage: string | null;
}

export interface ProviderCredentialMetadata {
  credential_id: string;
  provider_id: string;
  display_label: string;
  storage_mode: StorageMode;
  credential_state: CredentialState;
  revision: number;
  created_at: string;
  updated_at: string;
  last_validated_at: string | null;
  last_used_at: string | null;
  failure_code: string | null;
}

export interface SaveProviderCredentialInput {
  providerId: string;
  displayLabel: string;
  secretValue: string;
  sessionOnly?: boolean;
}

export interface SaveProviderCredentialResult {
  metadata: ProviderCredentialMetadata;
  storageMode: StorageMode;
  leaseExpiresAt: string;
  warningMessage: string | null;
}
