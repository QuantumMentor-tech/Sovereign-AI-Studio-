export function validateProductivityId(value: unknown, fieldName: string): string {
  if (typeof value !== "string" || value.trim().length === 0 || value.length > 120) {
    throw new Error(`Invalid ${fieldName}.`);
  }
  const trimmed = value.trim();
  if (!/^[A-Za-z0-9_-]+$/.test(trimmed)) {
    throw new Error(`Invalid ${fieldName}.`);
  }
  return trimmed;
}

export function validateProductivityRevision(value: unknown): number {
  if (typeof value !== "number" || !Number.isInteger(value) || value < 1) {
    throw new Error("expectedRevision must be a positive integer.");
  }
  return value;
}

export function validateRelativePathInput(value: unknown): string {
  if (typeof value !== "string" || value.trim().length === 0 || value.length > 1024) {
    throw new Error("relative_path must be a non-empty string up to 1024 characters.");
  }
  const trimmed = value.trim();
  if (trimmed.includes("..") || trimmed.startsWith("/") || trimmed.startsWith("\\") || /^[A-Za-z]:/.test(trimmed)) {
    throw new Error("relative_path must be workspace-relative without traversal.");
  }
  return trimmed;
}
