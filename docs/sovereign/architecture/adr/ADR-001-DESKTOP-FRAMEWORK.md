# ADR-001: Desktop Framework

**Status:** Accepted for architecture blueprint
**Date:** 2026-08-03

## Context

Sovereign AI Studio requires a cross-platform desktop application for Windows, macOS, and
Linux. The application must support a rich UI, local Python backend communication, file
system access via secure mediation, OS-level integration (trays, dialogs, updates), and
strict process isolation between the UI and backend secrets.

## Decision

Use **Electron** (main process + preload), **React**, **TypeScript**, and **Vite** for the
desktop application. Use **Monaco Editor** for code-editing workspaces.

## Alternatives Considered

| Alternative | Reason Not Selected |
|---|---|
| Tauri (Rust) | Smaller bundle size, but Rust core adds complexity for the AI backend integration; smaller ecosystem for AI-specific UI components |
| Qt (Python) | Cross-platform capable but web technology ecosystem is more accessible for the intended design system and specialist UI needs |
| tkinter | Insufficient for the required design quality and component richness |
| Web app only | Contradicts local-first strategy; no meaningful OS integration; can't bind to local backend without network exposure |
| NW.js | Less active ecosystem; fewer security primitives than Electron's current sandbox model |

## Benefits

- Mature, well-documented framework with active security patching
- Excellent Python subprocess management from Node.js
- Strong isolation model: context isolation + sandbox + preload API
- React ecosystem provides accessible component libraries
- TypeScript enables end-to-end type safety between renderer and preload
- Vite provides fast development builds
- Monaco Editor is a proven code editing component

## Risks

- Chromium bundle increases installer size (~150–200 MB baseline)
- Electron CVEs require prompt patching — dependency management discipline required
- Renderer process still has a web attack surface (XSS, CSP bypass attempts)

## Consequences

- Desktop uses the Electron security model: `contextIsolation: true`, `nodeIntegration: false`, sandbox renderer
- All renderer-to-backend communication via typed preload bridge (ADR-003)
- Renderer never accesses Node.js APIs or provider secrets
- Navigation restricted to prevent external URL loading in main window
- Content Security Policy enforced — no `unsafe-inline`, no `unsafe-eval`

## Security Implications

Electron's contextIsolation + sandbox model is the primary renderer defense. The preload bridge
must expose only allowlisted typed APIs. Any breach of this boundary would expose the user's
data and session to renderer-level code.

## Privacy Implications

Electron renders locally only. No Chromium telemetry to Google if using Electron-embedded Chromium
with telemetry disabled (must be verified during implementation).

## Cross-Platform Implications

Electron handles most platform differences for windowing and menus. Platform-specific behavior
(credential stores, GPU detection, shell differences) handled by platform adapters in the backend.

## Validation Plan

- Phase 3: Verify context isolation is enforced — renderer cannot access Node.js
- Phase 3: Verify CSP headers are applied and tested
- Phase 3: Verify no secret values are accessible from renderer devtools
- Phase 17: Accessibility audit on all three platforms

## Revisit Conditions

- Electron security model fundamentally broken
- Bundle size becomes unacceptable for target platforms
- Project owner approves a migration to Tauri or another framework
