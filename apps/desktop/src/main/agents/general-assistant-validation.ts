export function validateAssistantObject(
  input: unknown,
  label: string
): Record<string, unknown> {
  if (!input || typeof input !== "object" || Array.isArray(input)) {
    throw new Error(`Invalid ${label}: expected object.`);
  }
  return input as Record<string, unknown>;
}

export function validateAssistantId(value: unknown, label: string): string {
  if (typeof value !== "string" || !/^[a-zA-Z0-9._-]{1,128}$/.test(value)) {
    throw new Error(`Invalid ${label}.`);
  }
  return value;
}
