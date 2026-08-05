# Desktop Backend IPC Contract — Sovereign AI Studio

## Purpose

Defines the three approved backend IPC contracts added in Step 20.

## Existing Runtime Contract (Step 13)

Channel: `sovereign:desktop:get-app-runtime-info`  
Direction: Renderer → Main → response  
Count: 1

## New Backend Contracts (Step 20)

### backend:get-status

Direction: Renderer → Main  
Payload: none  
Response: `BackendStatusSnapshot` (sanitized)  
Sender validation: required  

### backend:restart

Direction: Renderer → Main  
Payload: none (no user-controlled data)  
Response: `BackendRestartResult` (sanitized)  
Sender validation: required  
Cooldown enforced: 5 seconds  

### backend:status-changed

Direction: Main → Renderer (push event)  
Payload: `BackendStatusSnapshot` (sanitized)  
Target: main window only  
Validation: payload shape validated before forwarding  

## Final IPC Contract Count: 4

## Sender Validation

All backend IPC handlers call `isSenderApproved(event.senderFrame)`.
Approved: local file:// and dev origin (127.0.0.1:5173).
Rejected: external origins, subframes, DevTools, destroyed frames.

## Forbidden Generic APIs

No `backend:request`, `backend:fetch`, `backend:proxy`, or `backend:shell` channels.
No channel that forwards arbitrary URLs or arguments to the backend.

## Preload API

```typescript
window.sovereign.backend.getStatus()        // → BackendStatusSnapshot
window.sovereign.backend.restart()          // → BackendRestartResult
window.sovereign.backend.onStatusChanged()  // → () => void (unsubscribe)
```

## Secret Exclusion

No channel carries: token, host, port, PID, command, environment, raw stderr.
