# Fallback Routing Policy (Step 47)

- Maximum targets: `4` (position 1 = primary, 2–4 = fallbacks), no duplicate target bindings, no cycles.
- Approved triggers: pre-output failures (`target-unavailable`, `runtime-start-failed`, `provider-unavailable`, `rate-limited-before-output`, `timeout-before-output`, `context-limit-discovered-before-output`, `resource-guard-blocked-before-output`, `model-source-missing`, `credential-invalid-before-output`).
- Never falls back automatically after visible/persisted output or on policy blocks (`secret-scan-block`, `budget-hard-limit`, `external-emergency-stop`, `user-cancelled`, etc.).
