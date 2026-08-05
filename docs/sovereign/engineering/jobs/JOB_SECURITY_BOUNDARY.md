# Job Security Boundary

## Threat Model

Local processes may attempt to submit arbitrary code disguised as task parameters.
The renderer is untrusted — it must not define handlers or bypass validation.

## Static Tasks Only

Handler is registered at startup. No user-provided callable. No importlib. No eval. No exec.

## Parameter Validation

Strict parameter schema. Size limit: 64 KiB. Unknown fields rejected.

## No Arbitrary Code

No shell task. No subprocess task. No eval task. No filesystem deletion. No network task.

## No Shell Execution

Workers execute only registered async Python coroutines.

## No External Network

Diagnostic task uses no network. Future tasks requiring network must be explicitly approved.

## Backend Authentication

All four job endpoints require Bearer authentication. No public job endpoint.

## Electron Main Ownership

Token and client remain in main process. Renderer never receives them.

## IPC Validation

All four IPC handlers call `isSenderApproved`. External senders rejected.

## Renderer Restrictions

No `fetch()`, no `XMLHttpRequest`, no `node:http` import in renderer/activity code.

## Result Redaction

Raw tracebacks never returned. Python class names never in error codes. Safe error messages only.

## Error Redaction

Error codes are stable strings. Messages are pre-defined safe strings.

## Size Limits

Parameters: 64 KiB. Results: 256 KiB. Queue: 100. History: 200.

## Test-Only Task Isolation

Test handlers never registered in production `create_app()`. Never appear in production catalog.

## Future Tool Execution Boundary

When real tool execution is added (Step 7+), it requires sandboxing, permission approval, and explicit security review. Job system alone is not sufficient.
