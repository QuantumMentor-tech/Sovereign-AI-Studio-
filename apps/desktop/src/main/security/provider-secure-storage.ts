/**
 * Electron safeStorage adapter with Linux `basic_text` refusal (Step 43).
 * Refuses persistent storage when OS-backed encryption is unavailable or uses `basic_text`.
 */
import type { SecureStorageBackend, SecureStorageStatus } from '../../shared/provider-credential-contracts';

export interface SafeStorageLike {
  isEncryptionAvailable(): boolean;
  isAsyncEncryptionAvailable?(): Promise<boolean>;
  encryptStringAsync?(plainText: string): Promise<Buffer>;
  decryptStringAsync?(encrypted: Buffer): Promise<unknown>;
  encryptString(plainText: string): Buffer;
  decryptString(encrypted: Buffer): string;
  getSelectedStorageBackend?(): string;
}

const KNOWN_BACKENDS = new Set<SecureStorageBackend>([
  'dpapi',
  'keychain',
  'gnome_libsecret',
  'kwallet',
  'kwallet5',
  'kwallet6',
  'basic_text',
  'unknown',
]);

export class ProviderSecureStorage {
  private readonly safeStorage: SafeStorageLike | null;
  private readonly platform: NodeJS.Platform;

  constructor(safeStorage: SafeStorageLike | null, platform: NodeJS.Platform = process.platform) {
    this.safeStorage = safeStorage;
    this.platform = platform;
  }

  async getStatus(): Promise<SecureStorageStatus> {
    if (!this.safeStorage) {
      return {
        encryptionAvailable: false,
        asyncAvailable: false,
        selectedBackend: 'unavailable',
        persistentStorageAllowed: false,
        fallbackMode: 'session-only',
        warningMessage: 'OS secure storage is unavailable; credentials will be held in memory for this session only.',
      };
    }

    const syncAvailable = Boolean(this.safeStorage.isEncryptionAvailable());
    const asyncAvailable =
      typeof this.safeStorage.isAsyncEncryptionAvailable === 'function'
        ? await this.safeStorage.isAsyncEncryptionAvailable()
        : syncAvailable;

    let backend: SecureStorageBackend = 'unknown';
    if (typeof this.safeStorage.getSelectedStorageBackend === 'function') {
      const raw = this.safeStorage.getSelectedStorageBackend();
      backend = KNOWN_BACKENDS.has(raw as SecureStorageBackend)
        ? (raw as SecureStorageBackend)
        : 'unknown';
    } else if (this.platform === 'win32' && (syncAvailable || asyncAvailable)) {
      backend = 'dpapi';
    } else if (this.platform === 'darwin' && (syncAvailable || asyncAvailable)) {
      backend = 'keychain';
    }

    const isLinuxInsecure =
      this.platform === 'linux' && (backend === 'basic_text' || backend === 'unknown');

    const persistentAllowed = (syncAvailable || asyncAvailable) && !isLinuxInsecure;

    let warningMessage: string | null = null;
    if (isLinuxInsecure) {
      warningMessage =
        'Linux secure storage is using an insecure basic_text/unknown backend. Persistent API-key storage is disabled; session-only memory storage is used.';
    } else if (!persistentAllowed) {
      warningMessage =
        'OS-backed encryption is unavailable. API keys can only be held in memory for this session.';
    }

    return {
      encryptionAvailable: syncAvailable || asyncAvailable,
      asyncAvailable,
      selectedBackend: backend,
      persistentStorageAllowed: persistentAllowed,
      fallbackMode: persistentAllowed ? 'os-encrypted' : 'session-only',
      warningMessage,
    };
  }

  async encrypt(plainText: string): Promise<Buffer> {
    if (!this.safeStorage) {
      throw new Error('Secure storage is unavailable.');
    }
    const status = await this.getStatus();
    if (!status.persistentStorageAllowed) {
      throw new Error(status.warningMessage ?? 'Persistent secure storage is not allowed.');
    }
    if (typeof this.safeStorage.encryptStringAsync === 'function') {
      return this.safeStorage.encryptStringAsync(plainText);
    }
    return this.safeStorage.encryptString(plainText);
  }

  async decrypt(encrypted: Buffer): Promise<string> {
    if (!this.safeStorage) {
      throw new Error('Secure storage is unavailable.');
    }
    const status = await this.getStatus();
    if (!status.persistentStorageAllowed) {
      throw new Error(status.warningMessage ?? 'Persistent secure storage is not allowed.');
    }
    if (typeof this.safeStorage.decryptStringAsync === 'function') {
      const res = await this.safeStorage.decryptStringAsync(encrypted);
      if (typeof res === 'string') return res;
      if (res && typeof res === 'object') {
        const obj = res as { plainText?: unknown; decryptedString?: unknown };
        if (typeof obj.plainText === 'string') return obj.plainText;
        if (typeof obj.decryptedString === 'string') return obj.decryptedString;
      }
      throw new Error('Unexpected decryptStringAsync return value.');
    }
    return this.safeStorage.decryptString(encrypted);
  }
}
