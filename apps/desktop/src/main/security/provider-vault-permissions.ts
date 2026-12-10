/**
 * File permission & atomic write helpers for the encrypted credential vault (Step 43).
 */
import * as fs from 'node:fs/promises';
import * as path from 'node:path';

export async function ensureVaultDirectory(vaultPath: string): Promise<void> {
  const dir = path.dirname(vaultPath);
  await fs.mkdir(dir, { recursive: true, mode: 0o700 });
  if (process.platform !== 'win32') {
    await fs.chmod(dir, 0o700).catch(() => undefined);
  }
}

export async function writeVaultAtomically(vaultPath: string, encryptedBlob: Buffer): Promise<void> {
  await ensureVaultDirectory(vaultPath);
  const tmpPath = `${vaultPath}.tmp-${process.pid}-${Date.now()}`;
  await fs.writeFile(tmpPath, encryptedBlob, { mode: 0o600 });
  if (process.platform !== 'win32') {
    await fs.chmod(tmpPath, 0o600).catch(() => undefined);
  }
  await fs.rename(tmpPath, vaultPath);
  if (process.platform !== 'win32') {
    await fs.chmod(vaultPath, 0o600).catch(() => undefined);
  }
}
