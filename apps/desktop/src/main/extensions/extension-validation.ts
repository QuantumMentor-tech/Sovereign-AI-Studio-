export function validateExtensionId(value: unknown, fieldName: string): string {
  if (typeof value !== "string" || value.trim().length === 0 || value.length > 120) {
    throw new Error(`Invalid ${fieldName}.`);
  }
  const trimmed = value.trim();
  if (!/^[A-Za-z0-9_.-]+$/.test(trimmed) || trimmed.includes("..")) {
    throw new Error(`Invalid ${fieldName}.`);
  }
  return trimmed;
}

export function validateExtensionRevision(value: unknown): number {
  if (typeof value !== "number" || !Number.isInteger(value) || value < 1) {
    throw new Error("expectedRevision must be a positive integer.");
  }
  return value;
}
