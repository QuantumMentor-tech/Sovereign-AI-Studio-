# ADR-012: Offline-First and Network Policy

**Status:** Accepted for architecture blueprint
**Date:** 2026-08-03

## Context

Sovereign AI Studio must provide genuine offline operation as a first-class feature.
External providers must be optional and visible. Local-only mode must completely block all
external network requests. The backend must not accidentally expose itself to the local
network. The architecture must make local-only mode verifiable and testable.

## Decision

Enforce three network policy rules at the architectural level:

1. **Loopback-only backend:** The Python backend always binds to 127.0.0.1 only. No configuration option changes this to 0.0.0.0. Validated in startup code and in tests.

2. **Local-only mode enforcement:** When local-only mode is active, the Policy Engine blocks ALL external provider calls, ALL network-requiring tools, ALL cloud embedding APIs, and ALL external telemetry. No bypass path exists.

3. **Explicit external opt-in:** External provider calls require user configuration AND are visible to the user before execution. Sensitive data requires additional confirmation per configured policy.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| Opt-out local-only mode (network by default) | Contradicts local-first strategy |
| Network access controlled only in UI | Backend could still make network calls if UI is bypassed |
| Network access controlled only in backend | Policy Engine must be authoritative; UI must show when network is used |
| Per-request user approval (no persistent mode) | Too disruptive for routine provider use; persistent mode is the right UX |

## Local-Only Mode Implementation Requirements

The Policy Engine must:
1. Read `local_only_mode` from user preferences at startup
2. Block any request that would result in outbound network traffic when mode is active
3. Return a clear error explaining local-only mode when a blocked request is attempted
4. Never make an exception for any service when mode is active

The backend must:
- Pass `PYTHONUTF8=1` in its environment (addresses Windows encoding known issue)
- Bind only to 127.0.0.1
- Verify at startup that no non-loopback socket is bound
- Reject requests without valid session token

## Network Policy Test Suite (Phase 10)

- Test 1: Local-only mode enabled → no outbound TCP connection observed
- Test 2: Local-only mode enabled → provider request returns policy error
- Test 3: Local-only mode enabled → network-requiring tool returns policy error
- Test 4: Backend started → verify bound socket is 127.0.0.1 only
- Test 5: Unauthenticated request to backend → rejected
- Test 6: Backend receives request from non-loopback address → rejected

## Privacy Implications

Local-only mode is the primary guarantee for users who cannot allow any external data transfer.
It must be reliable, verifiable, and independently testable. Failures in local-only enforcement
are Critical severity security findings.

## Revisit Conditions

- A specific feature requires background network access that cannot be made explicit
  (must be brought to project owner for approval and requires a new ADR)
