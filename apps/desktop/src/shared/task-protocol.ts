/**
 * Task protocol helpers — validated UUIDs and bounded strings.
 */

const UUID_RE = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;

export function isValidJobId(id: unknown): id is string {
  return typeof id === 'string' && UUID_RE.test(id);
}

export function isValidTaskType(t: unknown): t is string {
  return typeof t === 'string' && t.length > 0 && t.length <= 128 && t.includes('.');
}

export function isValidTaskVersion(v: unknown): v is string {
  return typeof v === 'string' && v.length > 0 && v.length <= 32;
}

export function clampLimit(limit: unknown, max = 50, defaultVal = 20): number {
  if (typeof limit !== 'number' || !Number.isInteger(limit)) return defaultVal;
  return Math.max(1, Math.min(limit, max));
}
