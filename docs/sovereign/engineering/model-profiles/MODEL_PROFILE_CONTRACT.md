# Model Profile Contract

**Phase 6, Step 34**

## 1. Purpose & Privacy Boundaries

A model profile is a reusable local runtime configuration bound to one registered `model_id`. Profiles must **never** contain prompt text, conversation history, provider keys, executable paths, backend paths, arbitrary CLI flags, shell commands, or environment variables.

## 2. Profile Fields & Compute Modes

- Fields: `profile_id`, `model_id`, `name`, `description`, `runtime_adapter_id`, `compute_mode`, `context_size`, `cpu_threads`, `batch_size`, `gpu_offload_layers`, `memory_map_enabled`, `memory_lock_enabled`, `execution_timeout_seconds`, `status` (`active` | `archived`), `is_default`, `revision`, `created_at`, `updated_at`, `archived_at`.
- Approved `compute_mode` values: `cpu`, `automatic`, `accelerator-preferred`.

## 3. Hard Limits

Enforced in `sovereign_backend.model_profiles.models` and `apps/desktop/src/main/model-profiles/model-profile-validation.ts`:

| Field | Minimum | Maximum |
|---|---|---|
| `name` | 1 char | 100 chars |
| `description` | 0 chars | 2,000 chars |
| `context_size` | 256 | 131,072 |
| `cpu_threads` | 1 | 256 |
| `batch_size` | 1 | 4,096 |
| `gpu_offload_layers` | 0 | 1,024 |
| `execution_timeout_seconds` | 10s | 600s |

## 4. Lifecycle, Default Selection & Revisions

- **Default profile**: At most one active default profile per `model_id`, enforced transactionally. Archived profiles cannot be default; archiving the default requires selecting another profile or clearing default.
- **Revisions**: Optimistic concurrency via `revision` / `expected_revision` on update and `set-default`.
- **Archive & Restore**: Soft-archive only (`status = 'archived'`); no hard deletion.
- **Compatibility states**: `compatible`, `compatible-with-warning`, `incompatible`, `unknown`.
