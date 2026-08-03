# API, IPC, and Contract Standards

> **Status:** Defined — Phase 2 Step 8
> **See also:** `docs/sovereign/architecture/adr/ADR-003-DESKTOP-BACKEND-COMMUNICATION.md`

---

## 1. Contract Requirements

Every contract between components must include:

| Field | Description |
|---|---|
| `version` | Contract version (breaking changes require increment) |
| `requestId` | Unique identifier for the request (for correlation and audit) |
| `correlationId` | Optional parent identifier for multi-step workflows |
| Input schema | Typed, validated input fields |
| Output schema | Typed output fields including success and error shapes |
| Error schema | Stable error codes, categories, messages |
| Cancellation | Whether and how cancellation is supported |
| Timeout | Default and maximum allowed duration |
| Permission context | Which agent, workspace, or user initiated the request |
| Audit context | Whether the operation must be recorded |

---

## 2. Structured Error Results

All operations that can fail must return structured error results, not raw exceptions at API boundaries.

**Required error fields:**

```typescript
interface ErrorResult {
  code: string;          // stable, machine-readable error code
  message: string;       // user-safe description
  category: ErrorCategory;
  retryable: boolean;
  details?: string;      // additional technical context (never secrets)
  requestId: string;
  jobId?: string;
}

type ErrorCategory =
  | "validation"
  | "configuration"
  | "permission"
  | "authentication"
  | "privacy"
  | "network"
  | "provider"
  | "model"
  | "tool"
  | "storage"
  | "database"
  | "resource"
  | "cancellation"
  | "compatibility"
  | "internal";
```

**Do not expose raw stack traces to normal users.**
Stack traces are available in local diagnostic logs, not in API responses.

---

## 3. Contract Versioning

Breaking contract changes require:
1. Version increment in the contract definition
2. Compatibility handling in the consumer (graceful degradation or clear error)
3. Migration notes explaining what changed and how to update
4. Tests proving both old and new contract behavior
5. Approval and decision ledger entry

**Version handshake:**
When the desktop connects to the Python backend, both sides exchange their contract version.
If incompatible, the backend returns a clear version mismatch error rather than silently failing.

---

## 4. IPC Rules

The preload bridge must follow these rules:

**No generic channels:**
```typescript
// Forbidden
ipcRenderer.send("app:action", { type: "doSomething", data: anyData });

// Required
ipcRenderer.invoke("bridge:sendMessage", request as ChatRequest);
```

**No arbitrary method invocation:**
```typescript
// Forbidden — renderer calling anything it wants
ipcRenderer.invoke(`bridge:${dynamicMethodName}`, args);

// Required — static allowlist
const ALLOWED_CHANNELS = new Set(["bridge:sendMessage", "bridge:cancelJob", ...]);
```

**Input validation at every boundary:**
```typescript
// In Electron main, before forwarding to backend:
ipcMain.handle("bridge:sendMessage", async (_event, rawRequest: unknown) => {
  const request = ChatRequestSchema.parse(rawRequest);  // validate first
  return await backendClient.sendMessage(request);
});
```

**No raw filesystem paths:**
```typescript
// Forbidden — raw path from renderer
ipcMain.handle("bridge:readFile", (_event, path: string) => fs.readFile(path));

// Required — workspace-scoped path
ipcMain.handle("bridge:readFile", (_event, workspacePath: string) => {
  const safe = resolveWorkspacePath(activeWorkspace, workspacePath);
  return fs.readFile(safe);
});
```

**No secrets in return values:**
```typescript
// Forbidden
return { sessionToken: currentToken, modelProfiles: [...] };

// Required — strip secrets before returning to renderer
return { modelProfiles: [...] };  // session token stays in main only
```

---

## 5. Backend API Rules

- All routes use structured request/response schemas
- All routes return the standard error shape on failure
- All routes have declared timeout behavior
- Routes that produce streaming responses use SSE with authenticated channels
- Routes that modify state are idempotent where possible
- All routes that accept user data validate input before processing

**Route naming (future FastAPI):**
```
POST /api/v1/jobs                 → create a new job
GET  /api/v1/jobs/{jobId}         → get job status
POST /api/v1/jobs/{jobId}/cancel  → cancel a running job
GET  /api/v1/jobs/{jobId}/stream  → SSE stream for a job
GET  /api/v1/health               → health check (no auth required)
```

---

## 6. Schema Standards

**Python schemas (Pydantic-compatible):**
```python
class JobCreateRequest(BaseModel):
    workspace_id: str
    intent: str
    agent_id: str | None = None
    model_profile_id: str | None = None
    timeout_seconds: int = Field(default=300, ge=1, le=3600)

class JobCreateResponse(BaseModel):
    job_id: str
    status: JobStatus
    created_at: str
```

**TypeScript schemas (packages/contracts):**
```typescript
export interface JobCreateRequest {
  readonly workspaceId: string;
  readonly intent: string;
  readonly agentId?: string;
  readonly modelProfileId?: string;
  readonly timeoutSeconds?: number;
}

export interface JobCreateResponse {
  readonly jobId: string;
  readonly status: JobStatus;
  readonly createdAt: string;
}
```

**Schema rules:**
- All schemas are versioned
- Fields that are always present are not optional
- Optional fields use `| undefined` in TypeScript, `Optional[T]` or `T | None` in Python
- Field names use `camelCase` in TypeScript contracts, `snake_case` in Python
- The serialization layer handles the conversion (not the domain objects)
