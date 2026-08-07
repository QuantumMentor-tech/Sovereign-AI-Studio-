# Job Event Stream Architecture

**Step 23 — Streaming Events, Progress, and Cancellation**

## Overview

The job event system replaces the Step 22 1-second polling loop with a Server-Sent Events (SSE) stream authenticated through Electron main. The renderer never makes HTTP requests directly.

## Component Layers

```
Backend (Python FastAPI)
  └── EventBroker          Bounded in-memory history, subscriber queues
  └── SSE endpoint         GET /api/v1/jobs/events (authenticated)
  └── Cancel endpoint      POST /api/v1/jobs/{id}/cancel

Electron Main (TypeScript)
  └── BackendJobEventStream  http.request SSE client (no browser EventSource)
  └── JobEventStore          Tracks lastEventId and session for reconnect
  └── SseLineParser          Incremental SSE chunk parser
  └── job-ipc.ts             Broadcasts events to renderer via IPC push

Renderer (React)
  └── JobEventProvider       Subscribes to IPC push events
  └── jobStoreReducer        Applies events to in-memory Map<id, JobSnapshot>
  └── ActivityContent        Renders live job list and detail panel
```

## Security Properties

- Token is NEVER in URL or query string
- Token is only in Authorization header (main-process HTTP client)
- Renderer receives sanitized `JobEventEnvelope` via IPC push — no token, no host, no port
- `isJobEventEnvelope()` guard runs in preload before forwarding to renderer
- `validateJobEvent()` additionally rejects envelopes containing `token`, `password`, or `auth_token` fields

## Reconnect Policy

`BackendJobEventStream` makes at most **3 reconnect attempts** with delays of 250ms, 500ms, 1000ms. After exhausting attempts, it transitions to `degraded` status. The activity page starts a 5-second fallback polling loop when degraded (max 60 seconds).

## Session Handling

Each backend startup generates a new `BackendSessionId`. When the session changes, the renderer reducer clears the job map and the activity page reloads from scratch.

## Event ID Replay

The client sends `Last-Event-ID` and `X-Backend-Session-Id` headers on reconnect. The broker replays events newer than the last known ID (up to 1000 retained). If there's a gap, `stream.reset` is emitted and the client reconciles via job list.
