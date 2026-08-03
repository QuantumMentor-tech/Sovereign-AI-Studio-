# apps/desktop/

> **Purpose:** Sovereign AI Studio cross-platform desktop application
> **Status:** Reserved
> **Owner Phase:** Phase 3
> **Runtime code allowed now:** No
> **Technology:** Electron + React + TypeScript + Vite (future)

---

## Purpose

This directory will contain the complete Sovereign AI Studio desktop application, including:

- Electron main process (desktop lifecycle, backend process management, session token)
- Secure preload bridge (typed IPC allowlist between renderer and main)
- React renderer (UI, user interaction, view state, accessibility)
- Design system integration
- Approval dialogs and agent interfaces
- Model Lab interface
- Native OS integration

## Architecture References

- [`docs/sovereign/architecture/MASTER_SYSTEM_ARCHITECTURE.md`](../../docs/sovereign/architecture/MASTER_SYSTEM_ARCHITECTURE.md) — Process architecture
- [`docs/sovereign/architecture/PROCESS_AND_TRUST_BOUNDARIES.md`](../../docs/sovereign/architecture/PROCESS_AND_TRUST_BOUNDARIES.md) — Desktop security boundaries
- [`docs/sovereign/architecture/adr/ADR-001-DESKTOP-FRAMEWORK.md`](../../docs/sovereign/architecture/adr/ADR-001-DESKTOP-FRAMEWORK.md) — Desktop framework decision

## Security Rules

- Context isolation: `contextIsolation: true`
- Node integration: `nodeIntegration: false`
- Content Security Policy: enforced
- Renderer must not access Node.js APIs directly
- Renderer must not hold provider API keys
- All backend communication routes through Electron main process

## Forbidden in This Step (Phase 2 Step 7)

- `package.json`
- `src/` directory or any TypeScript/JavaScript files
- Electron configuration files
- Vite configuration
- React components
- Assets or icons
- Test files
- Build output

## Future Planned Structure

```
apps/desktop/
├── src/
│   ├── main/          # Electron main process
│   ├── preload/       # Typed preload bridge
│   └── renderer/      # React application
└── tests/
    ├── unit/
    ├── component/
    ├── e2e/
    └── visual/
```

Implementation begins in Phase 3. This file documents the boundary only.
