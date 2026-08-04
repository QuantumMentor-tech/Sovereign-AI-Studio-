# Sovereign AI Studio Desktop Documentation

> **Status:** Phase 3 Step 13 — Foundation complete
> **Next Step:** Phase 3, Step 14: Main Navigation and Workspace Layout

---

## Documents

| Document | Purpose |
|---|---|
| [`DESKTOP_FOUNDATION_ARCHITECTURE.md`](DESKTOP_FOUNDATION_ARCHITECTURE.md) | Process boundaries and build architecture |
| [`DESKTOP_SECURITY_BASELINE.md`](DESKTOP_SECURITY_BASELINE.md) | Security controls and IPC allowlist |
| [`DESKTOP_BUILD_AND_RUN.md`](DESKTOP_BUILD_AND_RUN.md) | Build and launch commands |
| [`DESKTOP_TEST_BASELINE.md`](DESKTOP_TEST_BASELINE.md) | Test files, commands, and baseline results |
| [`DESKTOP_FOUNDATION_MANIFEST.json`](DESKTOP_FOUNDATION_MANIFEST.json) | Machine-readable step 13 manifest |

## Quick Commands

```bash
# Tests
pnpm test:desktop

# Build
pnpm build:desktop

# Verify build outputs
pnpm verify:desktop

# Type check
pnpm typecheck:desktop

# Development launch
pnpm dev:desktop

# Production launch
pnpm start:desktop
```

## Current Status

- Electron main, preload, and renderer process boundaries: **Active**
- One typed IPC contract (`getAppRuntimeInfo`): **Active**
- Dark foundation UI with status cards: **Active**
- Desktop tests (70 passing): **Active**
- Navigation, design system, backend: **Not yet implemented**
