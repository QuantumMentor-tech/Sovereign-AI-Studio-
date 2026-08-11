# Local Inference Runtime Adapters

**Phase 6 Step 33**

## Overview

Step 33 adds a static runtime-adapter framework for executing local models through llama.cpp and Transformers. It defines a bounded, safe one-shot inference contract with strict limits, resource guards, and no persistent prompt or output storage.

## Production Adapters

| Adapter | Requires | Package Kinds |
|---------|----------|---------------|
| `llama-cpp` | llama-cli / llama-server binary | gguf |
| `transformers` | torch + transformers + safetensors | transformers-package, safetensors-package |

Both adapters truthfully report `not-installed` when their required runtime is not available.

## Key Constraints

- **One active inference at a time** (MAX_SIMULTANEOUS_INFERENCE_JOBS = 1)
- **Prompt: max 4,000 chars** — never logged, never persisted
- **Output: max 128 tokens, 1 MiB** — never logged, never persisted
- **Execution timeout: 120 seconds**
- **Probe timeout: 2 seconds**
- **trust_remote_code = False always**
- **local_files_only = True always** (Transformers)
- **Safetensors only** for Transformers adapter (no unsafe pickle loads)
- **No downloading, no installing, no remote access**

## Smoke Test

The fixed smoke-test prompt is:
```
Return the single word READY.
```

This is application-defined and never user-editable in Step 33.

## Runtime States

`unavailable`, `available`, `preparing`, `ready`, `busy`, `degraded`, `failed`, `stopped`

## Architecture

```
Renderer       → window.sovereign.runtime.* (7 methods)
Preload        → 7 IPC channels (runtime:*)
Electron Main  → BackendRuntimeClient → Backend HTTP
Backend        → RuntimeCoordinator → AdapterRegistry → LlamaCppAdapter / TransformersAdapter
               → models.generate-once job task
               → sovereign_runtime_adapters, sovereign_model_runtime_bindings tables
```
