# TypeScript, React, and Electron Standards

> **Status:** Defined — Phase 2 Step 8
> **Applies to:** `apps/desktop/`, `packages/contracts/`, `packages/design-system/`

---

## 1. TypeScript Strictness

All TypeScript code must use strict mode. The following `tsconfig.json` baseline is required
(configured in Phase 2 Step 10 or earlier if needed):

```json
{
  "compilerOptions": {
    "strict": true,
    "noImplicitAny": true,
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,
    "exactOptionalPropertyTypes": true
  }
}
```

**Forbidden patterns:**
```typescript
// Forbidden — disables type safety
(value as SomeType).property         // type assertion without validation
// @ts-ignore                        // suppresses compiler error — almost never acceptable
any                                  // use unknown + narrowing instead

// Forbidden — incomplete discriminated union handling
function handle(state: JobState) {
  if (state === "running") { ... }
  // missing cases — use exhaustive check
}
```

**Required exhaustive handling:**
```typescript
function assertNever(value: never): never {
  throw new Error(`Unhandled case: ${JSON.stringify(value)}`);
}

function handleJobState(state: JobState): void {
  switch (state) {
    case "running": return handleRunning();
    case "completed": return handleCompleted();
    case "failed": return handleFailed();
    case "cancelled": return handleCancelled();
    default: return assertNever(state);
  }
}
```

**Type-only imports** (required where the import is only a type):
```typescript
import type { JobRequest } from "@sovereign/contracts";
```

---

## 2. React Components

**Use functional components only.** Class components are not permitted.

**Every component must:**
- Have one primary, named responsibility
- Receive typed props (no `any` in prop types)
- Support keyboard interaction for interactive elements
- Show a visible focus indicator
- Handle all mandatory interaction states (loading, empty, error, disabled, permission required)
- Avoid direct backend or filesystem access — all data flows through approved state management

**Prop type pattern:**
```typescript
interface AgentCardProps {
  agentId: string;
  displayName: string;
  isLoading: boolean;
  isDisabled?: boolean;
  onSelect: (agentId: string) => void;
}

export function AgentCard({ agentId, displayName, isLoading, isDisabled, onSelect }: AgentCardProps) {
  ...
}
```

**Forbidden:**
```typescript
function AgentCard(props: any) { ... }        // untyped props
function AgentCard({ ...everything }) { ... } // spread without type
```

---

## 3. React Hooks

Hooks must:
- Begin with `use` — no exceptions
- Follow React Rules of Hooks (no conditional calls)
- Clean up subscriptions, intervals, and async work in the cleanup function
- Cancel stale async operations when dependencies change
- Avoid `// eslint-disable-next-line react-hooks/exhaustive-deps` without documented justification

```typescript
// Good — cleanup pattern
function useJobStream(jobId: string) {
  const [tokens, setTokens] = useState<string[]>([]);

  useEffect(() => {
    let cancelled = false;
    const unsubscribe = bridge.onStream(jobId, (event) => {
      if (!cancelled) setTokens(prev => [...prev, event.token]);
    });

    return () => {
      cancelled = true;
      unsubscribe();
    };
  }, [jobId]);

  return tokens;
}
```

---

## 4. State Management

Distinguish these categories and choose appropriate tools for each:

| Category | Description | Where it lives |
|---|---|---|
| Local component state | Ephemeral UI state (open/closed, hover) | `useState` in component |
| Page state | State shared across a page's components | Context or page-level store |
| Session state | Active conversation, current agent | Session store |
| Server state | Data from backend (jobs, models, agents) | Query/cache layer |
| Persistent state | User preferences, workspace settings | Backend + persisted cache |

Do not collapse all application state into a single global store.
Do not store server-fetched data in a Redux-style global store when a query cache is appropriate.

---

## 5. Electron Main Process

Electron main owns:
- Application lifecycle (startup, shutdown, crash recovery)
- Window creation and management
- Python backend process spawning and termination
- Session authentication token (never passed to renderer)
- Native dialog mediation (file pickers, alert dialogs)
- OS integration (tray, deep links, notifications)
- Secure preload bridge registration
- Application update orchestration

**Electron main must NOT contain:**
- Domain AI logic
- Model inference
- Agent decision logic
- Provider call logic
- Database access beyond process lifecycle metadata

---

## 6. Preload Bridge

The preload bridge exposes only a typed, minimal, allowlisted API to the renderer.

**Rules:**
- Every exposed method is explicitly declared with TypeScript types
- Input validation is applied before forwarding to main
- No generic `ipcRenderer.send()` or `ipcRenderer.invoke()` passthrough
- Return values do not include secrets, session tokens, or raw filesystem paths
- The API is versioned — breaking changes require a version bump

**Pattern:**
```typescript
// preload/bridge.ts
const bridge: SovereignBridge = {
  sendMessage: (request: ChatRequest) =>
    ipcRenderer.invoke("bridge:sendMessage", request),

  cancelJob: (jobId: string) =>
    ipcRenderer.invoke("bridge:cancelJob", jobId),

  onStream: (jobId: string, callback: (event: StreamEvent) => void) => {
    const channel = `bridge:stream:${jobId}`;
    ipcRenderer.on(channel, (_event, data) => callback(data));
    return () => ipcRenderer.removeAllListeners(channel);
  },
};

contextBridge.exposeInMainWorld("sovereign", bridge);
```

---

## 7. Renderer

The renderer is the least-trusted process in the Electron architecture.

**The renderer must NOT:**
- Enable `nodeIntegration` — this must always be `false`
- Access `__dirname`, `process.env`, `require()`, or any Node.js API
- Call the Python backend directly
- Store provider API keys or session tokens
- Launch arbitrary processes
- Access the filesystem without mediation through the preload bridge

**Imports forbidden in renderer code:**
```typescript
import * as fs from "fs";          // forbidden — Node.js API
import { ipcMain } from "electron"; // forbidden — main process API
import path from "path";           // forbidden — use relative paths or contract types
```

---

## 8. Resource Cleanup

All subscriptions, listeners, timers, streams, and observers must be cleaned up:

```typescript
// Component cleanup
useEffect(() => {
  const unsubscribe = store.subscribe(handler);
  return () => unsubscribe();           // must return cleanup
}, []);

// Main process cleanup
app.on("before-quit", () => {
  backendProcess.kill();
  clearInterval(healthCheckInterval);
});
```

**Forbidden:** Components, hooks, or services that register listeners but never unregister them.
