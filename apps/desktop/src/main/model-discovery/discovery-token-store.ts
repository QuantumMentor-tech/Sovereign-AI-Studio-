import * as crypto from 'node:crypto';
import type { DiscoverySourceKind } from '../../shared/model-discovery-contracts.js';

const TOKEN_TTL_MS = 5 * 60 * 1000;

interface DiscoveryTokenEntry {
  readonly absolute_path: string;
  readonly source_kind: DiscoverySourceKind;
  readonly expires_at: number;
}

const store = new Map<string, DiscoveryTokenEntry>();

export function createDiscoveryToken(
  absolute_path: string,
  source_kind: DiscoverySourceKind,
): string {
  const token = crypto.randomUUID();
  store.set(token, { absolute_path, source_kind, expires_at: Date.now() + TOKEN_TTL_MS });
  setTimeout(() => store.delete(token), TOKEN_TTL_MS + 1000).unref();
  return token;
}

export function consumeDiscoveryToken(
  token: string,
): { absolute_path: string; source_kind: DiscoverySourceKind } | null {
  const entry = store.get(token);
  if (!entry || entry.expires_at < Date.now()) {
    store.delete(token);
    return null;
  }
  store.delete(token);
  return { absolute_path: entry.absolute_path, source_kind: entry.source_kind };
}

export function clearDiscoveryTokens(): void {
  store.clear();
}