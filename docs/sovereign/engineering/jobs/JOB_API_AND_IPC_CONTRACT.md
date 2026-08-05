# Job API and IPC Contract

## Backend Endpoints (new in Step 22)

| Method | Path | Auth | Purpose |
|---|---|---|---|
| GET | `/api/v1/tasks/catalog` | Bearer | Safe task catalog |
| POST | `/api/v1/jobs` | Bearer | Submit job (202) |
| GET | `/api/v1/jobs/{job_id}` | Bearer | Get job detail |
| GET | `/api/v1/jobs` | Bearer | List jobs |

## Final Protected Endpoint Count: 6

## IPC Channels (new in Step 22)

| Channel | Direction | Purpose |
|---|---|---|
| `tasks:get-catalog` | R→M | Fetch catalog |
| `jobs:submit` | R→M | Submit job |
| `jobs:get` | R→M | Get job by ID |
| `jobs:list` | R→M | List recent jobs |

## Final IPC Contract Count: 8

## Sender Validation

All four channels validate `isSenderApproved(event.senderFrame)`.

## Request ID Generation

`client_request_id`: UUID v4 generated in Electron main via `crypto.randomUUID()`. Renderer cannot supply it.

## Preload Methods

```
window.sovereign.tasks.getCatalog()          → TaskCatalogResponse
window.sovereign.jobs.submit(request)        → JobSnapshot
window.sovereign.jobs.get(jobId)             → JobSnapshot | null
window.sovereign.jobs.list(query)            → JobListResponse
```

## No Streaming

No `EventSource`, no `WebSocket`, no SSE channel. Polling used in Step 22.

## No Cancellation

No `jobs:cancel` IPC. No cancel endpoint. Step 23 scope.

## No Generic Backend Proxy

No `backend:request` or arbitrary URL IPC.
