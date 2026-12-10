# Streaming Generation and Cancellation Controls

**Phase 6, Step 36**

## Overview

Step 36 adds real-time local token streaming, bounded coalescing, private memory-only recovery buffers, snapshot reconciliation, and deterministic cancellation (`queued`, `preparing`, `streaming`, `cancelling`, terminal states) for Sovereign AI Studio sessions.

## Trust Boundary

`Runtime Adapter` -> `Backend Generation Coordinator` -> `Authenticated Backend SSE` -> `Electron Main Generation Stream Client` -> `Typed IPC` -> `Preload Bridge` -> `Renderer Session Store`.

The renderer never opens direct SSE connections, never receives the backend token, host, port, PIDs, model paths, or raw stderr.
