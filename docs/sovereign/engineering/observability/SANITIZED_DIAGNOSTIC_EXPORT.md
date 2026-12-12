# Sanitized Diagnostic Export

- Uses `.sovdiagnostic` ZIP archive containing `manifest.json`, `task-history.json`, `decision-traces.json`, `state-transitions.json`, `health-summary.json`, `performance-summary.json`, `environment-summary.json`, and `checksums.json`.
- Excludes prompts, responses, credentials, private paths, raw logs, and hardware serials.
- Saved via native Electron save dialog (`saveDiagnosticArchiveWithDialog`).
