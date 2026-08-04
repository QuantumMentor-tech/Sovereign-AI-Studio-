# Desktop Build and Run

> **Status:** Phase 3 Step 13

---

## Tool Versions

| Tool | Version |
|---|---|
| Node.js | 26.6.0 |
| pnpm | 11.20.0 |
| Electron | 43.1.0 |
| Vite | 8.1.4 |
| TypeScript | 6.0.3 |

## Dependency Synchronization

```bash
pnpm install --frozen-lockfile
```

## Development Launch

```bash
pnpm dev:desktop
```

This builds main and preload, starts Vite on `127.0.0.1:5173`, and launches Electron.
**Note:** Main and preload changes require a manual application restart in Step 13.

## Production Build

```bash
pnpm build:desktop
```

Outputs:
- `apps/desktop/dist/main/main.js` — Electron main (ESM)
- `apps/desktop/dist/preload/preload.cjs` — Preload (CJS)
- `apps/desktop/dist/renderer/` — React renderer (static)

## Production Launch

```bash
pnpm start:desktop
```

Loads local built HTML via `file://`. No development server required.

## Type Checking

```bash
pnpm typecheck:desktop
```

## Testing

```bash
pnpm test:desktop
```

## Build Verification

```bash
pnpm verify:desktop
```

## No Backend Statement

The Python backend is not started. No backend connection is attempted. The application displays `Backend: Not configured` honestly.
