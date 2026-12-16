const SAFE_ID_RE = /^[A-Za-z0-9._-]{1,128}$/;

export function validateEvaluationId(value: unknown, fieldName = 'id'): string {
  if (typeof value !== 'string' || !SAFE_ID_RE.test(value)) {
    throw new Error(`Invalid ${fieldName}`);
  }
  return value;
}

export function validateEvaluationObject(
  value: unknown,
  label = 'request'
): Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value)) {
    throw new Error(`Invalid ${label} payload`);
  }
  return value as Record<string, unknown>;
}
