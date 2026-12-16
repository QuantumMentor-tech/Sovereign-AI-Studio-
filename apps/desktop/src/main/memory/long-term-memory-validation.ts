const SAFE_ID_RE = /^[A-Za-z0-9_.:-]{1,120}$/;

export function validateLongTermId(value: unknown, fieldName = "id"): string {
  if (typeof value !== "string" || !SAFE_ID_RE.test(value.trim())) {
    throw new Error(`Invalid ${fieldName}.`);
  }
  return value.trim();
}

export function validateOptionalRevision(value: unknown): number | undefined {
  if (value === undefined || value === null) return undefined;
  if (typeof value !== "number" || !Number.isInteger(value) || value < 1) {
    throw new Error("Invalid expected_revision.");
  }
  return value;
}

export function validateObjectPayload(value: unknown, label = "payload"): Record<string, unknown> {
  if (!value || typeof value !== "object" || Array.isArray(value)) {
    throw new Error(`Invalid ${label}.`);
  }
  return value as Record<string, unknown>;
}
