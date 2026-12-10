/**
 * Corrupt vault quarantine & safe recovery (Step 43).
 */
import * as fs from 'node:fs/promises';

export async function quarantineCorruptVault(vaultPath: string): Promise<string | null> {
  try {
    await fs.access(vaultPath);
  } catch {
    return null;
  }
  const backupPath = `${vaultPath}.corrupt-${Date.now()}`;
  await fs.rename(vaultPath, backupPath);
  return backupPath;
}
