# Desktop Security Baseline

> **Status:** Phase 3 Step 13

---

## BrowserWindow Security Configuration

| Setting | Value | Requirement |
|---|---|---|
| `nodeIntegration` | `false` | Renderer has no Node.js access |
| `contextIsolation` | `true` | Renderer and preload are isolated |
| `sandbox` | `true` | OS-level sandboxing enabled |
| `webSecurity` | `true` | Same-origin and CSP enforced |
| `allowRunningInsecureContent` | `false` | Mixed content blocked |
| `webviewTag` | `false` | `<webview>` element disabled |
| `frame` | `true` | Native OS title bar required |

## IPC Allowlist

One channel is permitted: `sovereign:desktop:get-app-runtime-info`

No generic execution, filesystem, shell, or environment channels exist.

## Navigation Restrictions

- Navigation away from the approved renderer origin is blocked.
- Development: only `http://127.0.0.1:5173`
- Production: only `file://` local renderer HTML
- `0.0.0.0`, `localhost`, and remote hosts are rejected.

## New Windows

All `window.open()` calls are denied via `setWindowOpenHandler`.

## Permissions

All permission requests (notifications, media, geolocation, MIDI, clipboard, etc.) are denied by default.

## CSP

A restrictive Content Security Policy meta tag is set in the renderer HTML:
- `default-src 'self'`
- `object-src 'none'`
- `base-uri 'none'`
- `frame-ancestors 'none'`
- `form-action 'none'`

## Known Limitations

- External link handling is not implemented (planned for a future step).
- DevTools remain available in development mode.
- CSP is in the HTML meta tag only; a future step should also set it via headers when applicable.
