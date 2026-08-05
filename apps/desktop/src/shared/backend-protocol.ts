/**
 * Backend startup-descriptor protocol types and validators — Step 20.
 * Manual type guards — no schema-validation library.
 */

export const SUPPORTED_STARTUP_PROTOCOL_VERSION = '1.0' as const;
export const SUPPORTED_API_PROTOCOL_VERSION = '1.0' as const;
export const BACKEND_SERVICE_NAME = 'sovereign-backend' as const;
export const STARTUP_DESCRIPTOR_PREFIX = 'SOVEREIGN_BACKEND_READY' as const;

/** Maximum length for a single descriptor line (16 KiB) */
export const MAX_DESCRIPTOR_LINE_BYTES = 16_384;

/** Maximum safe string length for version/service fields */
const MAX_FIELD_LENGTH = 128;

/** Shape of the validated startup descriptor. */
export interface BackendStartupDescriptor {
  readonly startup_protocol_version: '1.0';
  readonly service: 'sovereign-backend';
  readonly host: '127.0.0.1';
  readonly port: number;
  readonly pid: number;
  readonly backend_version: string;
  readonly api_protocol_version: '1.0';
}

/**
 * Type guard: validates the startup descriptor from parsed JSON.
 * Rejects arrays, null, missing fields, wrong types, invalid values.
 */
export function isBackendStartupDescriptor(
  value: unknown,
  expectedPid?: number,
): value is BackendStartupDescriptor {
  if (value === null || typeof value !== 'object' || Array.isArray(value)) {
    return false;
  }
  const obj = value as Record<string, unknown>;

  // startup_protocol_version
  if (obj['startup_protocol_version'] !== SUPPORTED_STARTUP_PROTOCOL_VERSION) return false;

  // service
  if (obj['service'] !== BACKEND_SERVICE_NAME) return false;

  // host
  if (obj['host'] !== '127.0.0.1') return false;

  // port: integer 1–65535
  if (typeof obj['port'] !== 'number' || !Number.isInteger(obj['port']) ||
      obj['port'] < 1 || obj['port'] > 65535) {
    return false;
  }

  // pid: positive integer
  if (typeof obj['pid'] !== 'number' || !Number.isInteger(obj['pid']) || obj['pid'] <= 0) {
    return false;
  }

  // PID must match the spawned child when provided
  if (expectedPid !== undefined && obj['pid'] !== expectedPid) {
    return false;
  }

  // backend_version: non-empty bounded string
  if (typeof obj['backend_version'] !== 'string' ||
      obj['backend_version'].length === 0 ||
      obj['backend_version'].length > MAX_FIELD_LENGTH) {
    return false;
  }

  // api_protocol_version
  if (obj['api_protocol_version'] !== SUPPORTED_API_PROTOCOL_VERSION) return false;

  return true;
}

/**
 * Parse a single stdout line into a descriptor candidate.
 * Returns null when the line does not start with the expected prefix
 * or when the JSON is malformed.
 * Never logs raw line content.
 */
export function parseDescriptorLine(
  line: string,
  expectedPid?: number,
): BackendStartupDescriptor | null {
  const trimmed = line.trim();
  if (!trimmed.startsWith(STARTUP_DESCRIPTOR_PREFIX)) return null;

  const jsonPart = trimmed.slice(STARTUP_DESCRIPTOR_PREFIX.length).trim();
  if (!jsonPart) return null;

  try {
    const parsed: unknown = JSON.parse(jsonPart);
    if (isBackendStartupDescriptor(parsed, expectedPid)) {
      return parsed;
    }
  } catch {
    // Malformed JSON — treat as protocol failure
  }
  return null;
}
