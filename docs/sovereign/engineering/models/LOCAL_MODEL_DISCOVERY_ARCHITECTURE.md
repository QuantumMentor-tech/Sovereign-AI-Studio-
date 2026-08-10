# Local Model Discovery Architecture

**Phase 6 Step 32**

## Overview

Step 32 adds a secure, bounded local-model discovery system. It finds and identifies compatible local model files without loading weights, running inference, or accessing the network.

## Architecture

```
Renderer          → window.sovereign.models.discovery.selectSource(kind)
Preload           → 9 IPC channels (models:discovery-*)  
Electron Main     → Native dialog → Source token (5-min TTL, single-use)
                 → backend-model-discovery-client.ts → Backend HTTP
Python Backend    → discovery job → DiscoveryScanner → Format detectors
                 → DiscoveryRepository → SQLite (migration v7)
```

## Supported Formats

| Format | Package Kind | Inspection Depth |
|--------|-------------|-----------------|
| GGUF | `gguf` | Magic + header metadata (verified) |
| Safetensors | `safetensors-package` | JSON header only (verified) |
| Transformers dir | `transformers-package` | Allowlisted JSON files (reported) |
| PyTorch checkpoint | `pytorch-checkpoint` | Extension + size (inferred) |
| ONNX | `onnx-model` | Extension + signature (inferred) |

## Security Invariants

- Paths never reach renderer — source tokens only
- No weight loading — no torch.load, no tensor allocation
- trust_remote_code always False
- Symlinks rejected at root and during traversal
- Bounded: max depth 4, max entries 10000, max 30s
- No network access
- No ForgeMind integration

## Discovery Flow

1. User selects file/directory via native dialog
2. Electron main creates one-time token
3. Renderer gets safe_name + token (no path)
4. IPC forwards token to backend
5. Backend resolves token, creates discovery run
6. Job system runs `models.discover-local` task
7. Scanner traverses directory, runs format detectors
8. Candidates persisted to `sovereign_model_discovery_candidates`
9. User reviews candidates and registers chosen ones

## Database Tables (Migration v7)

- `sovereign_model_discovery_runs` — scan runs with private source root
- `sovereign_model_discovery_candidates` — detected candidates
- `sovereign_model_sources` — per-model private source records  
- `sovereign_model_metadata` — safe model metadata

Private `source_path_private` and `source_root_private` columns are never returned in API responses.
