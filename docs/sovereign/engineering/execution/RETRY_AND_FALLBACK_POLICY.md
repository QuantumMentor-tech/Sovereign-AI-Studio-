# Retry and Fallback Policy

- Max attempts per target: `2`
- Max retries per step: `2`
- Max retries per run: `5`
- Backoff schedule: `500ms`, `2000ms`
- Max fallback transitions per step: `3`
- Non-retryable categories: `validation-error`, `policy-denied`, `authorization-invalid`, `unsupported-kind`, `cancelled`, `internal-error`
- External fallback targets require `external-fallback` permission on the consumed grant.
