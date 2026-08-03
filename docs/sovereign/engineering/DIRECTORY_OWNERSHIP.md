# Directory Ownership

> **Status:** Phase 2 Step 8 — Ownership documented; engineering standards enforced

---

## Ownership Table

| Directory | Owner Subsystem | Phase | Content Type | Runtime or Dev | Security Class | Generated Allowed | User Data Allowed | Secrets Allowed | Network Code Allowed |
|---|---|---|---|---|---|---|---|---|---|
| `apps/` | All applications | Phase 3+ | Boundary only | Runtime | Standard | No | No | **No** | No |
| `apps/desktop/` | Desktop application | Phase 3 | Electron + React + TS | Runtime | Desktop (sandboxed renderer) | Build output only (not committed) | No | **No** | Via preload only |
| `services/` | All services | Phase 4+ | Boundary only | Runtime | Standard | No | No | **No** | No |
| `services/sovereign-backend/` | Python AI backend | Phase 4 | Python backend | Runtime | Backend (loopback only) | No | No | **No** | Loopback only |
| `packages/` | All packages | Phase 3+ | Boundary only | Both | Standard | No | No | **No** | No |
| `packages/contracts/` | Shared contracts | Phase 3 | Types and schemas | Both | Standard | No | No | **No** | No |
| `packages/design-system/` | Desktop UI | Phase 3 | React components | Runtime | Standard | Build (not committed) | No | **No** | No |
| `packages/agent-manifests/` | Agent framework | Phase 6 | Manifest JSON | Both | Standard | No | No | **No** | No |
| `packages/tool-manifests/` | Tool runtime | Phase 7 | Manifest JSON | Both | Standard | No | No | **No** | No |
| `packages/shared-config/` | Engineering | Phase 2 Step 8 | Dev config | Dev only | Standard | No | No | **No** | No |
| `legacy/` | Migration | Phase 15 | Future boundary | Runtime (future) | Standard | No | No | **No** | No |
| `legacy/forgemind/` | Model Lab | Phase 15 | Future legacy source | Runtime (future) | Standard | No | No | **No** | No |
| `scripts/` | Engineering | Phase 2 Step 8 | Automation scripts | Dev only | Standard | No | No | **No** | No |
| `tooling/` | Engineering | Phase 2 Step 8 | Dev tooling | Dev only | Standard | No | No | **No** | No |
| `tests/` (root) | Quality engineering | Phase 10+ | Cross-system tests | Dev only | Standard | No | No | **No** | Mock only |
| `tests/integration/` | Quality engineering | Phase 10+ | Integration tests | Dev only | Standard | No | No | **No** | Mock only |
| `tests/end-to-end/` | Quality engineering | Phase 10+ | E2E tests | Dev only | Standard | No | No | **No** | Mock only |
| `tests/security/` | Security | Phase 16 | Security tests | Dev only | High | No | No | **No** | Mock only |
| `tests/performance/` | Quality engineering | Phase 15 | Performance benchmarks | Dev only | Standard | Benchmark results | No | **No** | Mock only |

---

## Security Rules

### Secrets

**Secrets are NEVER allowed in any of the directories above.**

This means:
- No API keys
- No authentication tokens
- No database passwords
- No provider credentials
- No private URLs containing credentials
- No personal access tokens

Secrets belong in the OS credential manager (runtime) or environment variables (CI).
Never in repository source files.

### User Data

- User datasets do not belong in source directories
- Model files (`.gguf`, `.pt`, `.safetensors`) do not belong in source directories
- Checkpoints do not belong in source directories
- Training logs do not belong in source directories
- Private user workspaces do not belong in source directories

These artifact types are stored in platform-specific user data directories (configurable)
and registered in the artifact registry. They are not committed to the repository.

### Generated Build Output

- Build output (`dist/`, `build/`, `__pycache__/`) must not be committed
- Already covered by the root `.gitignore`
- Build steps run in CI; outputs are published as releases, not committed as source

### ForgeMind Active Directories (Repository Root)

The existing ForgeMind directories at the repository root are governed by the
ForgeMind compatibility contract, not by this ownership table.

| Directory | Governed By |
|---|---|
| Root `src/` | `docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md` |
| Root `tests/` | `docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md` |
| Root `config/` | `docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md` |
| Root `data/` | `docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md` |
