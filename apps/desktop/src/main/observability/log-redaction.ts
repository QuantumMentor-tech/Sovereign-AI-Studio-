/**
 * Log redaction for Electron main — Step 24.
 * Applied before in-memory retention, file serialization, and IPC forwarding.
 * Case-insensitive key matching + active-token string scanning.
 */

const SENSITIVE_KEY_RE = /authorization|token|secret|password|api_key|apikey|credential|cookie|session/i;
export const REDACTED = '[REDACTED]';
const MAX_SAFE_STRING_LENGTH = 512;
const MAX_ACTIVE_TOKENS = 8;

const _activeTokens: string[] = [];

export function registerActiveToken(token: string): void {
  if (!token || token.length < 16) return;
  if (!_activeTokens.includes(token)) {
    _activeTokens.push(token);
    if (_activeTokens.length > MAX_ACTIVE_TOKENS) _activeTokens.shift();
  }
}

export function clearActiveTokens(): void {
  _activeTokens.length = 0;
}

export function isSensitiveKey(key: string): boolean {
  return SENSITIVE_KEY_RE.test(key);
}

export function redactString(value: string): string {
  let result = value;
  for (const tok of _activeTokens) {
    if (result.includes(tok)) {
      result = result.split(tok).join(REDACTED);
    }
  }
  if (result.length > MAX_SAFE_STRING_LENGTH) {
    result = result.slice(0, MAX_SAFE_STRING_LENGTH) + '...[truncated]';
  }
  return result;
}

export function redactObject(data: unknown, depth = 0): unknown {
  if (depth > 8) return data;
  if (typeof data === 'string') return redactString(data);
  if (Array.isArray(data)) return data.map(item => redactObject(item, depth + 1));
  if (data !== null && typeof data === 'object') {
    const result: Record<string, unknown> = {};
    for (const [k, v] of Object.entries(data as Record<string, unknown>)) {
      result[k] = isSensitiveKey(k) ? REDACTED : redactObject(v, depth + 1);
    }
    return result;
  }
  return data;
}
