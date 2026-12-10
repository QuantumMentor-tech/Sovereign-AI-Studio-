/**
 * Redaction helpers ensuring secrets and vault paths never leak to logs or renderer (Step 43).
 */

export function redactSecretValue(_secret: string): string {
  return '[REDACTED]';
}

export function sanitizeVaultError(err: unknown): string {
  if (err instanceof Error) {
    // Strip any potential Windows/POSIX path fragments or long tokens from error text
    return err.message
      .replace(/[A-Za-z]:\\[^\s"']+/g, '[REDACTED_PATH]')
      .replace(/\/(?:Users|home|var|etc|tmp)\/[^\s"']+/g, '[REDACTED_PATH]')
      .replace(/sk-[A-Za-z0-9_\-]{12,}/g, '[REDACTED_KEY]');
  }
  return 'Credential vault operation failed.';
}
