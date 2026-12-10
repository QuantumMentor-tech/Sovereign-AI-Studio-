import * as fs from 'node:fs/promises';
import * as os from 'node:os';
import * as path from 'node:path';
import { describe, expect, it } from 'vitest';

import { ProviderSecureStorage, type SafeStorageLike } from '../../src/main/security/provider-secure-storage.js';
import { ProviderCredentialVault, VAULT_FILENAME } from '../../src/main/security/provider-credential-vault.js';
import { sanitizeVaultError } from '../../src/main/security/provider-vault-redaction.js';

function createMockSafeStorage(opts: {
  backend?: string;
  available?: boolean;
} = {}): SafeStorageLike {
  const available = opts.available ?? true;
  const backend = opts.backend ?? 'dpapi';
  return {
    isEncryptionAvailable: () => available,
    isAsyncEncryptionAvailable: async () => available,
    encryptStringAsync: async (plainText: string) =>
      Buffer.from(`ENC:${Buffer.from(plainText, 'utf8').toString('base64')}`, 'utf8'),
    decryptStringAsync: async (encrypted: Buffer) => {
      const str = encrypted.toString('utf8');
      if (!str.startsWith('ENC:')) throw new Error('Corrupt blob');
      return Buffer.from(str.slice(4), 'base64').toString('utf8');
    },
    encryptString: (plainText: string) =>
      Buffer.from(`ENC:${Buffer.from(plainText, 'utf8').toString('base64')}`, 'utf8'),
    decryptString: (encrypted: Buffer) => {
      const str = encrypted.toString('utf8');
      if (!str.startsWith('ENC:')) throw new Error('Corrupt blob');
      return Buffer.from(str.slice(4), 'base64').toString('utf8');
    },
    getSelectedStorageBackend: () => backend,
  };
}

describe('ProviderSecureStorage & ProviderCredentialVault (Step 43)', () => {
  it('refuses persistent storage on Linux when backend is basic_text', async () => {
    const storage = new ProviderSecureStorage(
      createMockSafeStorage({ backend: 'basic_text', available: true }),
      'linux'
    );
    const status = await storage.getStatus();
    expect(status.persistentStorageAllowed).toBe(false);
    expect(status.fallbackMode).toBe('session-only');
    expect(status.warningMessage).toContain('basic_text');

    const tmpDir = await fs.mkdtemp(path.join(os.tmpdir(), 'sov-vault-linux-'));
    try {
      const vault = new ProviderCredentialVault(tmpDir, storage);
      const saved = await vault.saveCredential({
        providerId: 'openai',
        displayLabel: 'Session Key',
        secretValue: 'sk-linux-session-123456',
      });
      expect(saved.storageMode).toBe('session-only');
      expect(saved.warningMessage).toBeTruthy();

      // Vault file must NOT exist on disk
      await expect(fs.access(path.join(tmpDir, VAULT_FILENAME))).rejects.toThrow();
    } finally {
      await fs.rm(tmpDir, { recursive: true, force: true });
    }
  });

  it('encrypts credentials into OS-backed vault without plaintext on disk', async () => {
    const storage = new ProviderSecureStorage(
      createMockSafeStorage({ backend: 'dpapi', available: true }),
      'win32'
    );
    const tmpDir = await fs.mkdtemp(path.join(os.tmpdir(), 'sov-vault-win-'));
    const secret = 'sk-persistent-secret-abcdef123456';
    try {
      const vault = new ProviderCredentialVault(tmpDir, storage);
      const saved = await vault.saveCredential({
        providerId: 'anthropic',
        displayLabel: 'Anthropic Key',
        secretValue: secret,
      });
      expect(saved.storageMode).toBe('os-encrypted');
      expect(saved.warningMessage).toBeNull();

      const rawDisk = await fs.readFile(path.join(tmpDir, VAULT_FILENAME), 'utf8');
      expect(rawDisk).not.toContain(secret);

      const entries = await vault.getAllEntriesForActivation();
      expect(entries).toHaveLength(1);
      expect(entries[0]?.entry.secret_value).toBe(secret);
    } finally {
      await fs.rm(tmpDir, { recursive: true, force: true });
    }
  });

  it('redacts paths and key prefixes from vault errors', () => {
    const sanitized = sanitizeVaultError(
      new Error(String.raw`Failed at C:\Users\alice\vault.dat with sk-proj-1234567890abcdef`)
    );
    expect(sanitized).not.toContain('alice');
    expect(sanitized).not.toContain('sk-proj-1234567890abcdef');
  });
});
