export function validateToolId(value: unknown, fieldName = "toolId"): string {
  if (typeof value !== "string" || value.trim().length < 3 || value.trim().length > 120) {
    throw new Error(`Invalid ${fieldName}.`);
  }
  return value.trim();
}

export function validateExpectedRevision(value: unknown): number {
  if (typeof value !== "number" || !Number.isInteger(value) || value < 1) {
    throw new Error("expectedRevision must be a positive integer.");
  }
  return value;
}
