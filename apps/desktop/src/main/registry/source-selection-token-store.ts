/**
 * Source selection token store — Step 28.
 * One-time tokens. 5-minute TTL. Main-process only.
 * Tokens map to absolute paths — never sent to renderer.
 */
import * as crypto from 'node:crypto';
import type { RegistryEntityKind } from '../../shared/registry-contracts.js';

const TOKEN_TTL_MS = 5 * 60 * 1000; // 5 minutes

export interface SelectionTokenEntry {
  readonly token: string;
  readonly entity_kind: RegistryEntityKind;
  readonly absolute_path: string;
  readonly safe_name: string;
  readonly size_bytes: number;
  readonly detected_extension: string;
  readonly expires_at: Date;
  used: boolean;
}

const _store = new Map<string, SelectionTokenEntry>();

export function createSelectionToken(
  entity_kind: RegistryEntityKind,
  absolute_path: string,
  safe_name: string,
  size_bytes: number,
  detected_extension: string,
): SelectionTokenEntry {
  const token = crypto.randomUUID();
  const expires_at = new Date(Date.now() + TOKEN_TTL_MS);
  const entry: SelectionTokenEntry = {
    token, entity_kind, absolute_path, safe_name, size_bytes,
    detected_extension, expires_at, used: false,
  };
  _store.set(token, entry);
  // Schedule cleanup
  setTimeout(() => { _store.delete(token); }, TOKEN_TTL_MS + 1000);
  return entry;
}

export function consumeSelectionToken(
  token: string,
  expected_kind: RegistryEntityKind,
): { absolute_path: string; safe_name: string; size_bytes: number } | null {
  const entry = _store.get(token);
  if (!entry) return null;
  if (entry.used) return null;
  if (entry.expires_at < new Date()) { _store.delete(token); return null; }
  if (entry.entity_kind !== expected_kind) return null;
  entry.used = true;
  _store.delete(token);
  return {
    absolute_path: entry.absolute_path,
    safe_name: entry.safe_name,
    size_bytes: entry.size_bytes,
  };
}

export function clearAllTokens(): void {
  _store.clear();
}

export function getTokenCount(): number {
  return _store.size;
}
