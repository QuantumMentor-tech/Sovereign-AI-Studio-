# Desktop Test Baseline

> **Status:** Phase 3 Step 13

---

## Test Files

| File | Purpose |
|---|---|
| `tests/package-contract.test.ts` | package.json structure and forbidden dependencies |
| `tests/security-policy.test.ts` | URL validation helpers and security constants |
| `tests/ipc-contract.test.ts` | IPC channel definitions and AppRuntimeInfo contract |
| `tests/renderer-app.test.tsx` | React component rendering with jsdom |
| `tests/build-contract.test.ts` | Vite config safety and renderer HTML integrity |
| `tests/renderer-isolation.test.ts` | Source scan for forbidden Electron/Node imports |

## Step 13 Baseline Results

| Metric | Result |
|---|---|
| Test files | 6 |
| Tests collected | 70 |
| Passed | 70 |
| Failed | 0 |
| Skipped | 0 |
| Duration | ~6s |

## Commands

```bash
# Run desktop tests
pnpm test:desktop

# Run all tests (Python + Desktop reported separately)
python -m pytest -p no:cacheprovider   # Python only
pnpm test:desktop                       # Desktop only
```

## Screenshot Evidence

Manual launch performed. Screenshot capture requires a GUI environment.
The native title bar is verified via `frame: true` in BrowserWindow configuration.
Dark theme is verified via CSS tokens and `color-scheme: dark`.
