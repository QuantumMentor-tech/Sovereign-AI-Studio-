# Desktop Foundation Architecture

> **Status:** Phase 3 Step 13

---

## Process Boundaries

```
┌─────────────────────────────────────────────────────────┐
│  Electron Main (High Trust)                              │
│  - Application lifecycle                                  │
│  - BrowserWindow creation                                 │
│  - Security policy                                        │
│  - IPC handlers                                           │
│  Has: Node.js, Electron, system APIs                     │
└────────────────────┬────────────────────────────────────┘
                     │ contextBridge (isolated)
┌────────────────────▼────────────────────────────────────┐
│  Preload Script (Privileged Bridge)                      │
│  - Exposes window.sovereign.desktop (frozen, typed)      │
│  - One approved invoke: getAppRuntimeInfo()              │
│  Has: contextBridge, ipcRenderer.invoke only             │
│  Does NOT expose: ipcRenderer object, process, require   │
└────────────────────┬────────────────────────────────────┘
                     │ window.sovereign (type-safe)
┌────────────────────▼────────────────────────────────────┐
│  Renderer (Sandboxed)                                    │
│  - React + TypeScript                                    │
│  - Foundation screen                                     │
│  Has: DOM, window.sovereign bridge only                  │
│  Does NOT have: Node.js, Electron, ipcRenderer           │
└─────────────────────────────────────────────────────────┘
```

## Build Architecture

| Process | Entry | Output | Format | Config |
|---|---|---|---|---|
| Main | `src/main/main.ts` | `dist/main/main.js` | ESM | `vite.main.config.ts` |
| Preload | `src/preload/preload.ts` | `dist/preload/preload.cjs` | CJS | `vite.preload.config.ts` |
| Renderer | `src/renderer/index.html` | `dist/renderer/` | static | `vite.renderer.config.ts` |

## Dependency Direction

- Renderer → imports from `src/shared/` (contracts, IPC channels) only
- Renderer → must NOT import Electron or Node modules
- Preload → imports from `src/shared/` and Electron preload APIs
- Main → imports from `src/shared/` and Electron main process APIs
- Shared → no imports from main, preload, or renderer

## IPC Contract (Step 13)

Channel: `sovereign:desktop:get-app-runtime-info`
- Request: no arguments
- Response: `AppRuntimeInfo` (readonly, serializable, no secrets)
- Backend status: always `'not-configured'`
