/**
 * IPC validation for compatible provider configurations — Step 42.
 * Rejects HTTP, userinfo, query strings, fragments, localhost, numeric IPs, and custom headers/bodies.
 */
import type {
  CompatibleProviderCreateRequest,
  CompatibleProviderUpdateRequest,
} from '../../shared/compatible-provider-contracts.js';

const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const SAFE_ID_RE = /^[a-zA-Z0-9._-]{1,128}$/;

export function validateCompatibleProviderId(raw: unknown): string | null {
  if (typeof raw !== 'string') return null;
  const trimmed = raw.trim();
  return UUID_RE.test(trimmed) || SAFE_ID_RE.test(trimmed) ? trimmed : null;
}

export function validateHttpsBaseUrl(raw: unknown): string | null {
  if (typeof raw !== 'string') return null;
  const trimmed = raw.trim();
  if (!trimmed || trimmed.length > 255) return null;
  try {
    const parsed = new URL(trimmed);
    if (parsed.protocol !== 'https:') return null;
    if (parsed.username || parsed.password) return null;
    if (parsed.search || parsed.hash) return null;
    if (parsed.pathname !== '' && parsed.pathname !== '/') return null;
    const host = parsed.hostname.toLowerCase();
    if (!host || host === 'localhost' || host.endsWith('.local') || host.includes('*')) return null;
    if (/^\d{1,3}(\.\d{1,3}){3}$/.test(host) || host.includes(':')) return null;
    return parsed.origin;
  } catch {
    return null;
  }
}

export function validateCompatibleCreate(raw: unknown): CompatibleProviderCreateRequest | null {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) return null;
  const obj = raw as Record<string, unknown>;
  if (typeof obj.display_name !== 'string') return null;
  const name = obj.display_name.trim();
  if (!name || name.length > 120) return null;
  const baseUrl = validateHttpsBaseUrl(obj.base_url);
  if (!baseUrl) return null;
  return { display_name: name, base_url: baseUrl };
}

export function validateCompatibleUpdate(raw: unknown): CompatibleProviderUpdateRequest | null {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) return null;
  const obj = raw as Record<string, unknown>;
  const out: CompatibleProviderUpdateRequest = {};
  if (obj.display_name !== undefined) {
    if (typeof obj.display_name !== 'string') return null;
    const name = obj.display_name.trim();
    if (!name || name.length > 120) return null;
    out.display_name = name;
  }
  if (obj.base_url !== undefined) {
    const baseUrl = validateHttpsBaseUrl(obj.base_url);
    if (!baseUrl) return null;
    out.base_url = baseUrl;
  }
  if (obj.enabled !== undefined) {
    if (typeof obj.enabled !== 'boolean') return null;
    out.enabled = obj.enabled;
  }
  if (obj.expected_revision !== undefined) {
    if (typeof obj.expected_revision !== 'number' || !Number.isInteger(obj.expected_revision)) return null;
    out.expected_revision = obj.expected_revision;
  }
  return out;
}

export function validateAllowlistIds(raw: unknown): string[] | null {
  if (!Array.isArray(raw) || raw.length > 500) return null;
  const out: string[] = [];
  for (const item of raw) {
    if (typeof item !== 'string') return null;
    const trimmed = item.trim();
    if (!trimmed || trimmed.length > 256) return null;
    for (let i = 0; i < trimmed.length; i++) {
      if (trimmed.charCodeAt(i) < 32) return null;
    }
    out.push(trimmed);
  }
  return out;
}
