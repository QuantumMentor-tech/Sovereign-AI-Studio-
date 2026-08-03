# tests/security/

> **Purpose:** Security and privacy policy tests across system boundaries
> **Status:** Test Boundary Reserved
> **Owner Phase:** Phase 16-17 (security hardening)

---

## Purpose

Security tests in this directory verify that trust boundaries, permission enforcement,
privacy guarantees, and security controls work correctly across all Sovereign AI Studio
components.

## Planned Test Areas

- Renderer isolation (cannot access Node.js APIs)
- Backend authentication (requests without valid session token are rejected)
- Backend loopback enforcement (no non-loopback traffic accepted)
- Session token not present in any log output
- Provider API key not accessible from renderer
- Tool workspace scope enforcement (no out-of-scope file access)
- Local-only mode network audit (zero external TCP connections)
- Prompt injection detection
- Data exfiltration guard (no private data in external requests)
- Emergency stop halts all active agents
- Agent disabling isolates the disabled agent

## Current State

No security tests exist. Test boundary reserved in Phase 2 Step 7.
