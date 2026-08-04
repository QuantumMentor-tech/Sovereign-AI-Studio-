# @sovereign/desktop

> **Status:** Phase 3 Step 13 — Desktop foundation active

## Purpose

The Electron, React, and TypeScript desktop application foundation for Sovereign AI Studio.

## Technology Stack

- **Runtime:** Electron 43.1.0
- **UI:** React 19.2.7 + TypeScript 6.0.3
- **Build:** Vite 8.1.4
- **Tests:** Vitest 4.1.10 + React Testing Library 16.3.2

## Security Baseline

- `nodeIntegration: false` — renderer has no Node.js access
- `contextIsolation: true` — isolated bridge
- `sandbox: true` — OS-level sandboxing
- `webSecurity: true` — CSP and same-origin enforced
- `frame: true` — native OS title bar

## Commands

```bash
pnpm dev:desktop        # Development launch
pnpm build:desktop      # Production build
pnpm start:desktop      # Production launch
pnpm typecheck:desktop  # Type checking
pnpm test:desktop       # Tests (70 passing)
pnpm verify:desktop     # Full verification
```

## Current Limitations

- No backend connection (Phase 4)
- No navigation (Phase 3 Step 14)
- No design system (Phase 3 Step 15)
- Main/preload changes require restart in development

See [`docs/sovereign/engineering/desktop/`](../../docs/sovereign/engineering/desktop/) for full documentation.
