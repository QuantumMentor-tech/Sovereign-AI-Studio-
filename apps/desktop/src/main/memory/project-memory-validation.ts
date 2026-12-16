const SAFE_PROJECT_ID_RE = /^[A-Za-z0-9_.:-]{1,120}$/;

export function validateProjectScopedId(value: unknown, fieldName = "id"): string {
  if (typeof value !== "string" || !SAFE_PROJECT_ID_RE.test(value.trim())) {
    throw new Error(`Invalid ${fieldName}.`);
  }
  return value.trim();
}

export function validateProjectPayloadObject(value: unknown, label = "payload"): Record<string, unknown> {
  if (!value || typeof value !== "object" || Array.isArray(value)) {
    throw new Error(`Invalid ${label}.`);
  }
  const obj = { ...(value as Record<string, unknown>) };
  // Renderer must not submit arbitrary project_id inside body; route projectId is authoritative.
  delete obj.project_id;
  return obj;
}

export function validateOptionalRevisionNumber(value: unknown): number | undefined {
  if (value === undefined || value === null) return undefined;
  if (typeof value !== "number" || !Number.isInteger(value) || value < 1) {
    throw new Error("Invalid expected_revision.");
  }
  return value;
}
