# ForgeMind Studio Changelog

All notable changes to this project will be documented in this file.

---

## 0.1.0 - Local Development Preview

### Sovereign AI Studio DeepSeek and Compatible Provider Integration (Phase 7 Step 42)

- Added migration v14 (`deepseek-compatible-provider-integration`): creates `sovereign_compatible_provider_endpoints` and `sovereign_compatible_provider_model_allowlists`. **LATEST_VERSION** advanced to **14**.
- **DeepSeek adapter (`providers/deepseek/`)**: fixed `https://api.deepseek.com` origin, Bearer auth, dynamic `/v1/models` 15-min cache with stale fallback, thinking-mode mapping (`disabled`, `provider-default`, `enabled` with `high`/`maximum` effort and sampling-parameter omission), `reasoning_tokens` tracking, and strict `reasoning_content` discard (never displayed, persisted, or logged).
- **Constrained OpenAI-compatible gateway (`providers/compatible/`)**: HTTPS-only base URL validation, pre-connection DNS-rebinding & SSRF IP-blocklist defense (`CompatibleNetworkGuard`), TLS verification, redirect blocking (`provider-redirect-rejected`), Bearer-only auth, fixed `/v1/models` and `/v1/chat/completions` paths, explicit model allowlists, soft archive/restore, and 10 authenticated endpoints + 10 typed IPC channels (`window.sovereign.compatibleProviders.*`).
- Added `deepseek-provider`, `deepseek-model-catalog`, `compatible-provider-registry`, and `compatible-provider-network-policy` health checks, Settings UI controls, fake-server & SSRF tests, and 11 engineering docs.

### Sovereign AI Studio Google Gemini Provider Integration (Phase 7 Step 41)

- Added `providers/gemini/` (`models.py`, `transport.py`, `error_mapping.py`, `content_safety.py`, `message_mapping.py`, `parameter_mapping.py`, `model_catalog.py`, `streaming.py`, `adapter.py`) implementing `BaseProviderAdapter` (`provider_id="google-gemini"`, `https://generativelanguage.googleapis.com`, `v1beta`, `x-goog-api-key` header, paginated `GET /v1beta/models` 15-min cache with stale fallback, `generateContent` & `streamGenerateContent?alt=sse`, `systemInstruction`, `usageMetadata`, and `promptFeedback`/`SAFETY` content-block normalization).
- Registered `GoogleGeminiProviderAdapter` in `build_default_provider_registry()`, added `google-gemini-provider`, `google-gemini-model-catalog`, and `google-gemini-streaming` health checks, and added the Google Gemini external-data warning to `ExternalProvidersPanel`.
- Added deterministic fake-server tests (`tests/test_gemini_provider.py`), desktop UI tests (`tests/gemini-provider-ui.test.tsx`), and 10 engineering docs under `docs/sovereign/engineering/providers/gemini/`.

### Sovereign AI Studio Anthropic Provider Integration (Phase 7 Step 40)

- Added `providers/anthropic/` (`transport.py`, `mapping.py`, `adapter.py`) implementing `BaseProviderAdapter` (`provider_id="anthropic"`, `https://api.anthropic.com`, `anthropic-version: 2023-06-01`, `x-api-key` header, `GET /v1/models` 15-min cache with stale fallback, `POST /v1/messages` with top-level `system` mapping, SSE streaming, refusal/content-block handling, `thinking` exclusion, and `request-id` tracking).
- Registered `AnthropicProviderAdapter` in `build_default_provider_registry()` and added `anthropic-provider` health check.
- Added deterministic fake-server integration tests in `tests/test_anthropic_provider.py`.

### Sovereign AI Studio OpenAI Provider Integration (Phase 7 Step 39)

- Added `providers/openai/` (`transport.py`, `mapping.py`, `adapter.py`) implementing `BaseProviderAdapter` (`provider_id="openai"`, `https://api.openai.com`, `v1`, `Authorization: Bearer` header, `GET /v1/models` 15-min cache with stale fallback, `POST /v1/chat/completions` text generation & SSE streaming with `include_usage`, `X-Request-Id` tracking, and content-filter/refusal normalization).
- Registered `OpenAIProviderAdapter` in `build_default_provider_registry()` and added `openai-provider` health check.
- Added deterministic fake-server integration tests in `tests/test_openai_provider.py`.

### Sovereign AI Studio Unified LLM Provider Abstraction (Phase 7 Step 38)

- Added migration v13 (`unified-llm-provider-abstraction`): creates `sovereign_external_providers` and `sovereign_provider_usage_records`. **LATEST_VERSION** advanced to **13**.
- **Unified provider package (`providers/`)**: canonical `ProviderRegistry`, normalized request/response/stream/model/usage/error models, `SessionCredentialStore` (in-memory only), `validate_provider_url` network policy, bounded retries (`250 ms`, `750 ms`), cooperative cancellation, and `ProviderGatewayService` enforcing `explicit_user_confirmed=True` and explicit provider enablement.
- **9 authenticated endpoints** under `/api/v1/providers*` and `providers` health check integration.
- **Electron IPC & Settings UI**: added `apps/desktop/src/main/providers/*`, exposed `window.sovereign.providers.*`, and added `External Providers` tab to Settings.

### Sovereign AI Studio Model Benchmarking and Resource Estimation (Phase 6 Step 37)

- Added migration v12 (`model-benchmarking-resource-estimation`): creates `sovereign_benchmark_runs`, `sovereign_benchmark_results`, and `sovereign_resource_calibrations`. **LATEST_VERSION** advanced to **12**.
- **Static benchmark suites & fixed prompts (`benchmarking/`)**: `quick` (1 warmup / 1 measured / 32 tokens / 3 min), `standard` (1 warmup / 3 measured / 64 tokens / 10 min), and `extended` (2 warmup / 5 measured / 128 tokens / 20 min) using fixed non-sensitive prompts stored in code. Never persists or logs prompts or generated outputs.
- **Owned-process resource observers (`resource_observers/`)**: Windows (`ctypes`), Linux (`/proc/<owned-pid>`), macOS (`resource.getrusage` / fixed `ps`), and optional accelerator observer with bounded `250 ms` polling (max `4,800` samples) and clean thread shutdown.
- **Statistical summaries, calibration & recommendations**: Python stdlib `statistics` summaries, profile-specific memory calibration (max 5 per profile), explainable advisory recommendations, and comparison eligibility without quality scores or leaderboards.
- **Production task `models.benchmark-profile` v1.0** (6 total production tasks) and **9 new authenticated endpoints** under `/api/v1/benchmark-suites`, `/api/v1/benchmarks*`, and `/api/v1/model-profiles/{profile_id}/*`.
- **Electron IPC & Benchmarking UI**: added `apps/desktop/src/main/benchmarking/*`, exposed `window.sovereign.benchmarks.*`, and added the accessible `Benchmarking and Resource Estimates` panel to the Models detail view.

### Sovereign AI Studio Streaming Generation and Cancellation Controls (Phase 6 Step 36)

- Added migration v11 (`streaming-generation-controls`): extends `sovereign_session_generation_runs` with safe telemetry columns and creates `sovereign_generation_stream_metadata`. **LATEST_VERSION** advanced to **11**.
- **Runtime adapter streaming**: extended `BaseRuntimeAdapter`, `LlamaCppAdapter`, and `TransformersAdapter` with `generate_stream(...)`, `output-limit` finish reason, bounded 256 KiB / 2,048-token limits, child termination, and `trust_remote_code=False` worker-thread stopping criteria.
- **Private generation streaming (`generation_streaming/`)**: 8 generation states, 10 event types, 50 ms / 20 events/sec / 4 KiB delta coalescing, memory-only bounded retention (512 events / 1 MiB / 5 min TTL), `Last-Event-ID` replay, `generation.snapshot` gap recovery, and `generation.stream-reset` on backend restart.
- **4 new authenticated endpoints**: `GET /api/v1/generations/events` (SSE), `GET /api/v1/generations/{generation_run_id}`, `POST /api/v1/generation-sessions/{session_id}/generate-stream`, `POST /api/v1/generations/{generation_run_id}/cancel`.
- **Electron main stream client & preload**: added `apps/desktop/src/main/generation/*` with bounded SSE parser (`16 KiB` line / `128 KiB` event / `256 KiB` buffer) and exposed `window.sovereign.generation.{start,get,cancel,onEvent}`.
- **Streaming Session UI**: replaced one-shot Send with streaming Send, `Stop Generation` control, temporary `Not saved` cancelled output handling, live metrics, and backend-restart interruption recovery.

### Sovereign AI Studio Prompt, Context, and Session Management (Phase 6 Step 35)

- Added migration v10 (`prompt-context-session-management`): creates `sovereign_prompt_templates`, `sovereign_generation_presets`, `sovereign_generation_sessions`, `sovereign_session_messages`, `sovereign_session_generation_runs`. **LATEST_VERSION** advanced to **10**.
- **Prompt templates**: `system`, `instruction`, `user` plain-text fragments (1–16,000 chars, no executable expressions), optimistic revisions, soft archive/restore.
- **Generation presets**: bounded parameters (`temperature`, `top_p`, `top_k`, `repetition_penalty`, `maximum_new_tokens`, `seed`, `stop_sequences`) with adapter-aware compatibility evaluation (`supported`, `partially-supported`, `unsupported`, `unknown`) without mutating saved presets.
- **Local sessions & messages**: persistent local sessions bound to project/workspace/model/profile, committed `user` and `assistant` messages, 500-message / 4 MiB session limits, deterministic context-window planner (`automatic-window`, `recent-messages`, `manual-selection`) with 5% safety reserve, and local-only token estimation (`ceil(utf8_bytes / 3)` heuristic fallback marked `inferred`).
- **One-shot session generation**: `models.generate-session-response` v1.0 (5 total production tasks). Persists user message before inference, never persists partial output or logs prompt/response content, and has no token streaming.
- **22 new API endpoints** and **22 typed IPC channels** exposed via `window.sovereign.promptTemplates.*`, `window.sovereign.generationPresets.*`, and `window.sovereign.sessions.*`.
- Added **Local Sessions** section inside the Models route with session list/search/archive, editor, context preview, message history, memory-only draft protection, prompt-template manager, generation-preset manager, and explicit local-persistence privacy notice.

### Sovereign AI Studio Quantization and Model Profile Management (Phase 6 Step 34)

- Added migration v9 (`quantization-and-model-profiles`): creates `sovereign_model_families`, `sovereign_model_variants`, `sovereign_model_profiles`, `sovereign_model_profile_recommendations`. **LATEST_VERSION** advanced to **9**.
- **Quantization detection**: verified (GGUF header) → reported (manifest) → inferred (filename) → unknown. Never overrides verified from filename.
- **Model families**: groups related quantized variants. User approves family membership.
- **Model variants**: one variant per registered model. Linked to family. Quantization + confidence.
- **Model profiles**: reusable runtime configs. Name, adapter, compute mode, context, threads, batch, GPU layers, memory map/lock, timeout. Hard limits enforced. No paths, no prompts, no env vars.
- **One default profile per model** — enforced transactionally. Archiving default requires selecting another.
- **No hard deletion** — archive/restore only.
- **Memory estimation**: conservative file-size-based estimates with documented assumptions. Never claimed as guarantees.
- **Hardware-aware recommendations**: advisory only. Resource tier guidance. No hardware fingerprint.
- **Recommendations require user approval** — never auto-applied. Expire after 24h. Max 5 per model.
- **Profile compatibility evaluation**: checks adapter state, context limit, memory pressure, GPU availability, CPU thread count.
- **models.test-profile task** v1.0 (4 total production tasks): fixed smoke-test prompt, bounded execution.
- **19 API endpoints** added for model variants, families, profiles, recommendations, memory estimates, compatibility, and tests.
- **19 desktop IPC channels and preload methods** expose the same typed operations through `window.sovereign.modelProfiles.*`.
- Added model-only Quantization and Profiles panels with explicit loading, error, empty, validation, compatibility, and advisory states.
- Backend: 1,855 passed, 3 skipped. Desktop: 1,930+ passed. No new dependencies. Lockfiles unchanged.



### Sovereign AI Studio Local Inference Runtime Adapters (Phase 6 Step 33)

- Added migration v8 (`local-runtime-adapters`): creates `sovereign_runtime_adapters` and `sovereign_model_runtime_bindings`. **LATEST_VERSION** advanced to **8**.
- **Static adapter registry**: 2 production adapters — `llama-cpp` and `transformers`.
- **llama.cpp adapter**: probes llama-cli/llama-server/main. Fixed argument construction. No shell. No renderer flags. Allowlisted only. 2-second probe timeout. 120-second execution timeout.
- **Transformers adapter**: probes installed torch+transformers+safetensors packages. local_files_only=True. trust_remote_code=False. Safetensors-only (no pickle loads). CUDA/MPS auto-detected.
- **RuntimeCoordinator**: one active execution lock, adapter probe, compatibility resolution, generate-once dispatch, shutdown cleanup.
- **Resource guard**: advisory memory check before execution. CPU never blocked for lack of GPU.
- **models.generate-once** task v1.0: bounded job-based inference. Max 4000-char prompt, 128 tokens, 120s timeout, 1 MiB output. Prompt never logged or persisted.
- **3 production tasks total** (self-check, discover-local, generate-once).
- **7 API endpoints**: list-adapters, probe, compatibility, prepare, generate-once, stop, status.
- **7 IPC channels**: runtime:list-adapters, probe-adapters, get-compatibility, prepare-model, generate-once, stop, get-status.
- **7 preload methods**: window.sovereign.runtime.*
- **Fixed smoke-test prompt**: "Return the single word READY." — never user-editable.
- **RuntimePanel**: accessible runtime UI, no general prompt editor, no window.confirm().
- No dependencies added. No downloading. Missing runtimes truthfully report not-installed.
- Backend: **1718 passed, 3 skipped**. Desktop: **1899 passed, 6 skipped**. Lockfiles unchanged.



### Sovereign AI Studio Local Model Discovery (Phase 6 Step 32)

- Added migration v7 (`local-model-discovery`): creates `sovereign_model_discovery_runs`, `sovereign_model_discovery_candidates`, `sovereign_model_sources`, `sovereign_model_metadata`. Additive. **LATEST_VERSION** advanced to **7**.
- **GGUF detection**: reads magic, version, and bounded header metadata (architecture, quantization, context length). Verified confidence. Never loads tensor data.
- **Safetensors detection**: reads bounded JSON header only. Verified confidence. Never reads tensor data.
- **Transformers package detection**: reads only allowlisted JSON files (config.json, tokenizer_config.json etc). trust_remote_code=False always. No network.
- **PyTorch checkpoint detection**: extension + size only. NEVER calls torch.load. NEVER unpickles.
- **ONNX detection**: extension + magic bytes only. NEVER loads the graph.
- **DiscoveryScanner**: bounded (max depth 4, max entries 10000, max 30s, max candidates 500). Symlinks rejected. No traversal outside root.
- **Discovery job** (`models.discover-local` v1.0): production task with progress and cooperative cancellation. 2 production tasks total.
- **8 new API endpoints**: start, list-runs, get-run, list-candidates, register, ignore, refresh-source, get-metadata.
- **9 new desktop IPC channels**: models:discovery-select-source, start, list-runs, get-run, list-candidates, register-candidate, ignore-candidate, refresh-source, get-metadata.
- **9 preload methods**: window.sovereign.models.discovery.* namespace.
- **Source tokens**: UUID v4, 5-min TTL, single-use, kind-scoped. Renderer gets safe_name + token only.
- **Duplicate detection**: backend-private canonical path comparison.
- **Missing source detection**: availability refresh checks path existence.
- **Discover Local Models panel**: accessible UI with no paths displayed.
- 7 new backend test files (110+ tests). 2 new desktop test files (28 tests).
- Backend: 1597 passed, 3 skipped. Desktop: 1864 passed, 6 skipped. No new dependencies. Lockfiles unchanged.



### Sovereign AI Studio Hardware Capability Detection (Phase 6 Step 31)

- Added `sovereign_backend/hardware/` package: models, normalization, privacy, cache, probe_runner, service, platforms (common/windows/linux/macos), accelerators (nvidia/amd/apple).
- **CPU detection**: stdlib + platform-specific adapters. Architecture normalized (amd64→x86_64, aarch64→arm64 etc). Instruction hints approved allowlist (sse4_2, avx, avx2, avx512, neon). Vendor normalized.
- **Memory detection**: /proc/meminfo (Linux), sysctl (macOS), ctypes MEMORYSTATUSEX (Windows). available_bytes ≤ total_bytes enforced.
- **Storage detection**: shutil.disk_usage on data directory. Path never returned in response.
- **NVIDIA detection**: nvidia-smi with fixed `--query-gpu=name,memory.total,driver_version --format=csv,noheader,nounits`. No UUID. No serial. runtime_available=False.
- **AMD detection**: rocminfo / rocm-smi with fixed args. No unique IDs. runtime_available=False.
- **Apple Metal detection**: system_profiler SPDisplaysDataType -json. Serial fields discarded. metal hint only. runtime_available=False.
- **Probe runner**: Allowlist-only executables. Fixed arguments. shell=False. 2-second timeout. 256 KiB output limit. Sanitized environment. Non-fatal failures.
- **Cache**: Memory-only. 60-second TTL. Cleared on shutdown. No database persistence. No fingerprint.
- **Privacy**: No hostname, username, serial, MAC, IP, path, or environment in any response. Synthetic device IDs only (gpu-0, gpu-1). assert_no_pii() validation.
- **Resource tiers**: <8 GiB=constrained, 8–16=standard, 16–32=capable, ≥32=high-capacity. Advisory only.
- **Runtime readiness**: model_runtime_installed=False, local_inference_ready=False (Step 31). Future runtime steps activate.
- **2 API endpoints**: GET /api/v1/hardware/capabilities, POST /api/v1/hardware/refresh. Both auth-gated. No renderer probe options accepted.
- **2 IPC channels**: hardware:get, hardware:refresh. 2 preload methods: window.sovereign.hardware.get/refresh.
- **Hardware panel**: HardwarePanel component in Settings → System (via Models route integration). No serial, no path, no Install Driver button.
- **Health component**: hardware-detection in health checks. not-configured/healthy/degraded/unavailable.
- **18 backend test files** (170+ tests). **5 desktop test files** (85+ tests). No new dependencies. Lockfiles unchanged.
- Backend: 1474 passed, 1 skipped. Desktop: 1834 passed, 6 skipped.



### Sovereign AI Studio Backup, Import, Export, and Recovery System (Phase 5 Complete)

- Added migration v6 (`backup-and-recovery-history`): creates `sovereign_backup_history` and `sovereign_recovery_operations` tables. Additive, no backup required. **LATEST_VERSION** advanced to **6**.
- Added **Full Backup** (`.sovbackup`): SQLite online backup API creates consistent snapshot; written to temp, atomically replaced. ZIP with manifest.json, database/sovereign.sqlite3, checksums.json. SHA-256 checksums. No WAL/SHM included.
- Added **Backup Validation**: manifest checksum, database checksum, archive structure, future schema rejection.
- Added **Portable Export** (`.sovexport`): sanitized user records (profile, preferences, projects, workspaces, selection, models, datasets, artifacts). Private source paths excluded. Per-entry SHA-256 checksums. Consistent snapshot via online backup API.
- Added **Import Planning**: read-only plan builder classifying records as create/update/skip/conflict/invalid. Never mutates database.
- Added **Import Apply**: transactional merge in dependency order (profile → preferences → projects → workspaces → models/datasets/artifacts). ID remapping. FK validation. Full rollback on failure.
- Added **Restore Validation**: archive safety, manifest, checksum, future schema check.
- Added **Full Restore**: validates backup, creates mandatory safety backup, stages restored DB, applies pending migrations, atomic swap, health verification, automatic rollback on failure. Safety backup limit: 3.
- Added **Recovery History**: `RecoveryHistoryManager` records every backup and restore operation without paths.
- Added **Archive Safety**: path traversal blocked, symlinks blocked, drive-letter paths blocked, UNC paths blocked, duplicate entries blocked, entry count limited (100), compression ratio limited (100:1), total size limited.
- Added **Maintenance Mode**: process-level flag for backup/restore serialization.
- Added **8 API endpoints**: POST /api/v1/backups/create, /validate; POST /api/v1/exports/create; POST /api/v1/imports/plan, /apply; POST /api/v1/recovery/restore/validate, /apply; GET /api/v1/recovery/history.
- Added **13 desktop IPC channels** and 4 preload namespaces: `window.sovereign.backup`, `.export`, `.import`, `.recovery`.
- Added **Backup and Recovery** settings tab with full encryption warning, no native `confirm()`, accessible controls.
- Added **One-time path tokens**: 5-minute TTL, UUID v4, single-use, kind-scoped. Renderer receives only `safe_name + token`.
- Added **Native dialog service**: save dialogs for backup/export, open dialogs for import/restore. Renderer controls no dialog properties.
- Added CLI commands: `backup create/validate`, `export create`, `import plan/apply`, `recovery validate/restore/history`.
- **Phase 5 complete**: 6 database migrations, all domain data persisted, all governance in place.
- 140+ new backend tests (10 files). 5 new desktop tests. Updated 11 existing version assertions.
- Backend: 1303 passed, 1 skipped. Desktop: 1781 passed, 6 skipped. No new dependencies. Lockfiles unchanged.



### Sovereign AI Studio Schema Migration Governance

- Added migration v5 (`migration-governance`): creates `sovereign_schema_state` (schema fingerprint singleton) and `sovereign_migration_runs` (migration execution audit history). Additive, no backup required.
- **LATEST_VERSION** advanced to **5**.
- Added `SchemaStateManager` — maintains singleton row tracking `current_schema_version`, `schema_fingerprint`, `migration_status`, `last_successful_migration_version`, `last_migration_run_id`.
- Added `SchemaFingerprint` — deterministic SHA-256 of applied migration set (version + name + checksum ordered). Truncated to 12 chars for API display.
- Added `MigrationPlanner` — read-only plan builder. Returns `SchemaStatusResponse` and `MigrationPlanResponse`. Never mutates the database.
- Added `MigrationPreflight` — validates checksums, future-schema detection, backup requirements, destructive migration gates before any application.
- Added `MigrationRunner` — transactional executor with `threading.Lock` concurrent protection, run history recording, schema state updates post-apply.
- Added `MigrationHistoryManager` — records run lifecycle (running → succeeded/failed) in `sovereign_migration_runs`. Failure codes truncated to 64 chars.
- Added risk classification system: `additive` / `column-add` / `index-add` / `destructive`. Destructive migrations are blocked from auto-apply.
- Added backup requirement gate: migrations with `requires_backup=True` blocked unless `verified_backup_available=True`.
- Added **GET /api/v1/database/schema** — safe schema status endpoint. No path, no DB ID, no raw SQL.
- Added **GET /api/v1/database/migrations/plan** — safe migration plan endpoint. Read-only, auth-gated.
- Added `sovereign-backend database plan` CLI command (read-only plan display).
- Added `sovereign-backend database migrate --dry-run` flag.
- Updated `DatabaseManager` with `_init_schema_state`, `_refresh_schema_state`, `get_migration_planner()`.
- Updated `database health` degraded state when migrations are available.
- Added 7 new error codes: `database_migration_in_progress`, `database_migration_failed`, `database_migration_plan_invalid`, `database_migration_backup_required`, `database_migration_not_permitted`, `database_schema_state_inconsistent`, `database_schema_fingerprint_mismatch`.
- Added `scripts/verify_schema_compatibility.py` — release verification script.
- 142 new backend tests (19 files). 5 new desktop tests. Updated 7 existing schema version assertions.
- Backend: 1145+ tests pass. Desktop: 1677+ tests pass. No new dependencies. Lockfiles unchanged.



### Sovereign AI Studio Model, Dataset, and Artifact Registry

- Added migration v4 (`model-dataset-artifact-registry`): creates `sovereign_models`, `sovereign_datasets`, `sovereign_artifacts` tables with 9 indexes. No file execution, no content parsing.
- Three entity kinds with strict validation: models (gguf/safetensors/pytorch/onnx/other), datasets (jsonl/json/csv/parquet/text/other), artifacts (document/image/archive/configuration/report/other).
- Two source modes: `metadata-only` (no file, availability=unknown) and `local-file` (Electron main selects via native dialog, path stored privately in SQLite).
- Path security: renderer never receives absolute path. Electron main opens dialog, creates one-time 5-minute UUID token, renderer gets only safe_name/size/extension/token. Token consumed by main when creating backend record. Backend stores path privately, never returns it in API responses.
- File validation: absolute path, not a symlink, regular file, extension matches entity kind, denied extensions rejected (.exe, .bat, .sh, etc.). No file content read.
- Availability states: available/missing/unknown. Refresh checks existence/size without reading content. Revision bumped only when public state changes.
- 21 new authenticated endpoints (7 per entity: list/create/get/update/archive/restore/refresh). Final total: 48 protected endpoints.
- 7 new IPC channels: registry:select-source/list/create/get/update/change-status/refresh. Final total: 38 invokable channels.
- Models route changed from `placeholder` → `available`. Available routes: home, workspaces, models, activity, settings (5). Total routes: 9.
- RegistryPage: Models/Datasets/Artifacts tabs, registry list, detail panel, create form, archive/restore controls. No model loading, no content parsing.
- 1003 backend tests pass (1 skipped for symlink on Windows). 1672 desktop tests pass. No new dependencies.



- Added migration v3 (`projects-and-workspaces`): creates `sovereign_projects`, `sovereign_workspaces`, `sovereign_workspace_selection` tables with 6 optimized indexes. No filesystem, no deletion.
- Project records: UUID v4 ID, name (max 120 chars, case-insensitive uniqueness among active), description (max 2000 chars), status (active/archived), revision, timestamps. Archive is reversible; hard deletion is not implemented.
- Workspace records: belong to exactly one project (foreign key enforced), name unique within active project, workspace_type (general/development/research/documentation/testing — descriptive only, no filesystem/shell side effects), revision.
- Active selection singleton (`local-selection`): persists active project and workspace across restarts. Revision-safe. Cleared on archive of referenced items.
- Optimistic concurrency on all updates and selection changes. 409 on revision conflict.
- Archiving a project atomically archives all its active workspaces in the same transaction and clears the selection if affected.
- Restoring a project does NOT auto-restore workspaces. Restoring a workspace requires its parent project to be active.
- 14 new authenticated endpoints: list/create/get/update/archive/restore projects (6), list/create/get/update/archive/restore workspaces (6), get/set selection (2). Final total: 27 protected endpoints.
- Added `projects/` and `workspaces/` backend packages with models, repositories, services using Step 25 connection architecture.
- Added 14 new IPC channels. Final total: 31 invokable channels.
- Preload: `window.sovereign.projects.*` (6 methods), `window.sovereign.workspaces.*` (8 methods including selection).
- Workspaces route changed from `placeholder` → `available`. Available routes: home, workspaces, activity, settings (4). Total routes: 9.
- `WorkspacesPage`: search, status filter, project list, project detail, workspace list, workspace detail, create forms, archive/restore controls.
- `ArchiveControl`: accessible confirmation dialog explaining consequences, no native `confirm()`.
- `WorkspaceSelection`: `Project / Workspace` header display, truncation, accessible labels.
- 914 backend tests pass. 1585 desktop tests pass. No new dependencies. Lockfiles unchanged.



- Added migration v2 (`user-profile-and-preferences`): creates `sovereign_user_profile` (display name, preferred name, locale, time zone, revision) and `sovereign_user_preferences` (onboarding completed, sidebar collapsed, restore last route, last route, motion preference, revision). No job, project, workspace, or credential tables.
- Added singleton profile record (`local-user`) with strict validation: display name max 80 chars, no control chars; locale BCP 47 pattern; time zone IANA format; preferred name max 50 chars.
- Added singleton preferences record (`local-preferences`) with approved fields only: 3 motion values (system/reduced/full), 9 approved route IDs, boolean flags. No arbitrary keys, no theme selector.
- Added optimistic concurrency: every PUT/PATCH requires `expected_revision`; mismatched revision returns HTTP 409 with `profile_revision_conflict` or `preferences_revision_conflict`.
- Added `GET/PUT /api/v1/profile` and `GET/PATCH /api/v1/preferences` (authenticated). Final protected endpoint count: 13. Public endpoint count: 1.
- Added `profile/` and `preferences/` backend packages with models, repository, service layers using Step 25 connection/transaction architecture.
- Added health components: `user-profile` and `preferences` (healthy when singleton exists and readable; no values exposed in health response).
- Added 4 new IPC channels: `profile:get`, `profile:update`, `preferences:get`, `preferences:update`. Final IPC count: 13 invokable channels.
- Added preload bridge: `window.sovereign.profile.get/update()`, `window.sovereign.preferences.get/update()`.
- Added `ProfileProvider`, `useProfile`, `ProfileForm` — loads profile when backend is ready, tracks drafts separately, revision-conflict safe, no browser storage.
- Added `PreferencesProvider`, `usePreferences`, `PreferencesForm` — sidebar, motion, restore-last-route, onboarding status. No localStorage.
- Added `BackendProfileClient` (main-process) with fixed paths only. `profile-payload-validation.ts` validates all IPC input before forwarding.
- 781 backend tests pass. 1459 desktop tests pass. Both lockfiles unchanged. No new dependencies.



- Established backend-exclusive SQLite database architecture using the Python standard library (`sqlite3`) only. No ORM. No external packages. Lockfiles unchanged.
- Added `database/` package with: config, errors, models, pragmas, connection factory, transaction helpers, migration engine, database manager, and health integration.
- Fixed database filename (`sovereign.sqlite3`) in a trusted application data directory (`SOVEREIGN_BACKEND_DATA_DIR`). Renderer cannot select path or filename.
- WAL journal mode, foreign key enforcement, 5s busy timeout, NORMAL synchronous on every connection.
- Short-lived connections with `sqlite3.Row` factory. One `asyncio.Lock` for write serialization. All blocking SQLite work via `asyncio.to_thread`.
- Migration engine: SHA-256 checksums, atomic application with `BEGIN IMMEDIATE`, fresh-database auto-bootstrap, existing-database auto-migrate requires opt-in, future-schema rejected, checksum-mismatch rejected.
- Initial migration v1 (`initial-system-schema`): creates only `sovereign_schema_migrations` and `sovereign_database_metadata`. No domain tables, no job tables, no user tables.
- Database identity: UUID v4 `database_id` generated on fresh bootstrap, stable across restarts. Never displayed in normal UI. Never included in API responses.
- Quick integrity check (`PRAGMA quick_check`) on every startup. Full `integrity_check` available via CLI.
- Deep health database component updated: shows healthy/unhealthy/not-configured based on `DatabaseManager` state. No path in response.
- Runtime capability `database` reports `active` after successful initialization.
- Database CLI commands: `sovereign-backend database status`, `database migrate`, `database verify`.
- Electron main resolves trusted data directory from `app.getPath('userData')/sovereign-data`. Path passed to backend only through child environment. Never exposed through preload or IPC.
- `setDataDir()` added to `BackendLifecycleManager`. `buildBackendChildEnv` extended with optional `dataDir`.
- Settings System Health panel shows database status (ready/not configured). No path, no ID, no reset/delete buttons.
- 650 backend tests pass. 1346 desktop tests pass. No new dependencies.



- Added a cross-layer safe error taxonomy with 13 stable categories (authentication, authorization, validation, not-found, conflict, capacity, timeout, cancellation, unavailable, dependency, protocol, integrity, internal), explicit retryability rules, and category metadata in every error envelope.
- Added correlation IDs (X-Correlation-ID, UUID v4 only) generated in Electron main for user-initiated operations, propagated to the backend, returned in responses, and included in safe errors and structured logs.
- Strengthened backend structured logs: added correlation_id, component, job_id, event_id fields; hard 32 KiB per-line limit; forbidden fields enforced (authorization, token, secret, password, request_body, response_body, job_parameters, job_result, hostname, working_directory).
- Added active-token scanning to redaction: registered active tokens are detected and replaced in log strings before in-memory retention, file serialization, and IPC forwarding.
- Added Electron-main structured JSONL logging: sovereign-main.jsonl and sovereign-backend.jsonl in the approved app log directory. Log rotation with 5 MiB active file limit, 5 rotated files, and a 32 KiB per-line cap using Node stdlib only.
- Added backend stderr ingestion: valid JSON lines parsed, redacted twice, forbidden fields stripped (pid, token, authorization), source metadata added, written to sovereign-backend.jsonl. Malformed non-JSON lines handled safely.
- Added logging-failure resilience: write failure marks the sink degraded without crashing Electron. Never retries in a tight loop. Never uploads logs.
- Added deep-health endpoint: GET /api/v1/health/details (authenticated). Returns component health and safe metrics. Under 250ms target. No PID, port, host, path, or token in response. Final protected endpoint count: 9.
- Added 14 health components: backend-service, task-registry, job-manager, worker-pool, job-queue (utilization thresholds: 70% degraded, 90% unhealthy), event-broker, event-streaming, logging-emitter, database (not-configured), models, providers, agents, tools, memory.
- Added generation-safe deep-health monitor in Electron main: 30-second polling, immediate check on backend ready, no overlapping requests, stops before restart/shutdown, bound to lifecycle generation, never restarts backend.
- Added bounded health history: 50 snapshots in memory, never persisted, never exposed as full history to renderer.
- Added 3 health IPC channels (health:get, health:refresh, health:changed). Final IPC channel count: 13. Added health:get(), health:refresh(), health:onChanged() to preload bridge.
- Added System Health UI in renderer: overall status, active component rows (text-based, not color-only), future capability status, last-check time, Refresh Health button, log-retention policy summary. No log viewer, no log paths, no export.
- Added accessible health announcements: transitions to unhealthy/degraded/recovery announced via live region. No announcement for every scheduled poll.
- Phase 4 is complete (Steps 19–24). No new dependencies. Both lockfiles unchanged. ForgeMind unchanged.



- Replaced the Step 22 1-second polling loop with an authenticated SSE stream from the backend through Electron main to the renderer. The renderer never makes HTTP requests directly.
- Added an `EventBroker` with bounded in-memory history (1,000 events), bounded subscriber queues (256 entries), monotonic event IDs, heartbeats (15s), and session-ID tracking per backend startup.
- Added a `sse_event_generator` that handles heartbeats, `Last-Event-ID` replay, session-change resets (`stream.reset`), and backpressure removal of slow subscribers.
- Added two new job states — `cancelling` and `cancelled` — plus `ACTIVE_STATES` and `CANCELLABLE_STATES` constants to the backend model.
- Added a `POST /api/v1/jobs/{job_id}/cancel` endpoint that transitions queued jobs directly to `cancelled` and running jobs to `cancelling`, signals the `CancellationHandle`, and returns the updated snapshot.
- Added a `GET /api/v1/jobs/events` authenticated SSE endpoint.
- Added `ExecutionContext` injected into task handlers: `report_progress()`, `is_cancellation_requested()`, `checkpoint()`.
- Added `ProgressReporter` with monotonic sequence, message/stage truncation, and automatic percentage derivation.
- Added `CancellationHandle` with 5-second cooperative grace period before force-cancellation of the asyncio task.
- Updated the diagnostic task to report 5 progress events (20%→100%) with cooperative cancellation checkpoints.
- Added `BackendJobEventStream` (Node.js `http.request` SSE client) with incremental `SseLineParser`, `JobEventStore` for reconnect state, 3 bounded reconnect attempts (250ms/500ms/1000ms), and 60s no-data timeout.
- Added `isJobEventEnvelope` and `validateJobEvent` guards in preload: reject envelopes containing `token`, `password`, or `auth_token` fields. `isValidJobIdForCancel` enforces UUID v4 format.
- Added two new IPC channels: `jobs:cancel` (invoke) and `jobs:event` (push). Total: 6 channels.
- Extended preload bridge: `window.sovereign.jobs.cancel()` and `window.sovereign.jobs.onEvent()`.
- Added `jobStoreReducer` with stale-revision rejection, session-change reset, and progress application.
- Added `JobEventProvider` / `useJobEvents` — subscribes to IPC push events, applies to in-memory `Map<id, JobSnapshot>`.
- Added `JobProgress` component with `<progress>` element (determinate or indeterminate), stage label, and message.
- Added `JobCancelControl` component — cancel button that calls `window.sovereign.jobs.cancel`, shows "Cancelling…" while in progress, shows error on failure, returns `null` for terminal states.
- Added `EventStreamStatusIndicator` for live/degraded/disconnected feedback.
- Rewrote `ActivityPage` to use `JobEventProvider`, 5s fallback poll (max 60s) when degraded, and no 1s polling.
- Added 419 backend tests and 1,177 desktop tests (all passing). 6 real-backend integration tests skipped.
- Preserved token secrecy, loopback-only binding, Electron security boundaries, accessibility baseline, visual baselines, navigation structure, design system, and ForgeMind compatibility.
- Confirmed that no new dependency, lockfile change, database, persistent job history, model, provider, agent, tool, memory system, package, installer, or updater was added.



- Added a static backend task registry with strict parameter, result, timeout, and catalog contracts.
- Added an in-memory local job system with UUID job identifiers, monotonic revisions, idempotent client request handling, bounded FIFO queueing, two asynchronous workers, execution timeouts, result-size limits, and bounded terminal-job retention.
- Added the first production task, Backend Self-Check, which validates the safe local backend task foundation without exposing secrets, paths, ports, process identifiers, providers, models, or user data.
- Added authenticated task-catalog, job-submission, job-detail, and job-list backend endpoints.
- Added fixed Electron-main job-client methods, four typed IPC contracts, four secure preload methods, strict sender and payload validation, and no generic backend proxy.
- Converted the Activity route into a functional interface with task discovery, diagnostic-task execution, recent job history, job details, manual refresh, and bounded temporary polling.
- Added registry, state, queue, worker, timeout, idempotency, retention, shutdown, API, IPC, preload, renderer, polling, security, and real-backend integration tests.
- Preserved the canonical backend lifecycle manager, token secrecy, Electron security boundaries, native title bar, route IDs, accessibility baseline, visual baseline system, and ForgeMind compatibility.
- Confirmed that no new dependency, lockfile change, streaming system, progress event, cancellation system, database, persistent job history, model, provider, agent, tool, memory system, package, installer, or updater was added.

### Sovereign AI Studio Backend Process Lifecycle Manager

- Hardened the existing Electron-owned backend lifecycle manager into the canonical process supervisor for Sovereign AI Studio.
- Added an explicit lifecycle transition table, invariant validation, serialized start, stop, restart, and quit operations, idempotent start and stop behavior, and final-quit priority.
- Added monotonic process generations and stale-event rejection for startup descriptors, child exits, readiness responses, health checks, timeouts, shutdown callbacks, and resume checks.
- Added monotonic renderer-safe status revisions and rejection of duplicate or out-of-order backend status events.
- Added a non-overlapping health scheduler, suspend-time monitoring pause, authenticated resume revalidation, bounded automatic-restart policy, and deterministic manual-restart behavior.
- Added bounded main-only lifecycle history, listener cleanup, timer cleanup, window-recreation handling, development-signal handling, race tests, stress tests, stale-event tests, power-event tests, and real-process orphan checks.
- Preserved the secure Step 20 communication boundary, existing IPC contracts, preload methods, Dashboard, Settings, native title bar, Electron security settings, Python backend API, accessibility baselines, visual baselines, and ForgeMind compatibility.
- Confirmed that no new dependency, lockfile change, backend endpoint, task system, streaming system, database, model, provider, agent, tool, memory system, package, installer, or updater was added.

### Sovereign AI Studio Electron-Owned Backend Integration

- Added Electron-main ownership of the Sovereign Python backend process, including secure launch, startup-descriptor parsing, authenticated readiness verification, health monitoring, controlled restart, unexpected-exit handling, and graceful shutdown.
- Added fresh per-process bearer-token generation using cryptographically secure random bytes, sanitized child environments, fixed shell-free launch commands, and strict loopback, protocol, host, port, service, and process validation.
- Added a main-process authenticated backend client with fixed endpoints, request timeouts, response-size limits, safe error mapping, and no generic renderer proxy.
- Added typed backend status, restart, and status-changed IPC contracts with sender validation and a minimal secure preload bridge.
- Added live sanitized backend status to the Dashboard, System Settings, workspace header, and status bar without exposing the backend token, host, port, PID, command, environment, or raw logs.
- Added backend lifecycle, parser, client, environment, token, IPC, preload, renderer, restart, shutdown, process-integration, secret-leak, and renderer-boundary tests.
- Preserved the native title bar, renderer sandbox, context isolation, disabled Node integration, local-first security model, design system, navigation, product interfaces, accessibility baselines, visual baselines, and ForgeMind compatibility.
- Confirmed that no new dependency, lockfile change, database, persistent settings, model, provider, agent, tool, memory system, package, installer, or updater was added.

### Sovereign AI Studio Python Backend Foundation

- Added the first production-structured Sovereign Python backend package using FastAPI, Uvicorn, Pydantic, and a `src`-layout architecture.
- Added loopback-only binding, operating-system-assigned ephemeral ports, pre-bound socket startup, and a versioned machine-readable readiness descriptor.
- Added bearer-token authentication, constant-time token comparison, strict environment configuration, host validation, request-size protection, security headers, request IDs, normalized API errors, structured logging, and secret redaction.
- Added a minimal public liveness endpoint (`GET /-/live`), authenticated readiness endpoint (`GET /api/v1/health/ready`), and authenticated safe runtime-metadata endpoint (`GET /api/v1/meta/runtime`).
- Added backend CLI commands for serving, diagnostics, version reporting, and redacted effective configuration.
- Added backend unit, ASGI, socket, startup-protocol, authentication, security, error, logging, package-boundary, no-network, and subprocess smoke tests (224 tests).
- Preserved the complete Phase 3 desktop implementation, native title bar, Electron security boundaries, single typed IPC contract, navigation, Dashboard, onboarding, Settings, design system, visual baselines, and ForgeMind compatibility.
- Confirmed that no Electron backend lifecycle, desktop backend connection, database, model, provider, agent, tool, memory system, package, installer, or updater was implemented.

### Sovereign AI Studio Accessibility, Responsive, and Visual Baselines

- Added application-level route announcements, live-region support, focus hardening, forced-colors styling, higher-contrast styling, text-spacing resilience, and zoom-resilience protections.
- Added a dependency-free Electron UI audit runner for live accessibility checks, responsive-layout checks, deterministic screenshot capture, platform-specific visual baselines, native-image pixel comparison, and local difference artifacts.
- Added exactly five approved visual scenarios covering expanded and compact Dashboard layouts, Settings, onboarding, and a placeholder destination.
- Added accessibility, focus-order, forced-colors, text-spacing, zoom, responsive-audit, visual-runner, pixel-comparison, and Phase 3 completion tests.
- Added keyboard-only, screen-reader, viewport, zoom, text-spacing, and visual-baseline verification documentation.
- Preserved the native title bar, Electron security boundaries, single typed IPC contract, nine route IDs, Dashboard, onboarding, Settings, dark visual identity, reusable component library, and ForgeMind compatibility.
- Confirmed that no external dependency, lockfile change, backend, database, persistent settings, model, provider, agent, tool, memory system, package, installer, or updater was added.
- Marked Phase 3 complete after all accessibility, responsive, visual, security, regression, and preservation gates passed.

### Sovereign AI Studio Dashboard, Onboarding, and Settings

- Added a truthful Dashboard interface showing project readiness, setup checklist, guided setup access, quick navigation, privacy status, and runtime information (toggleable via session preference).
- Added a five-step guided onboarding flow (Welcome, Privacy, Interface Preferences, Navigation, Finish) using session-only state — no persistence.
- Added functional Settings with General (density, runtime details, reset), Accessibility (motion), Privacy & Security (read-only invariants), and System (safe runtime fields) tabs.
- Added three session-only preferences: interface density (comfortable/compact), motion (system/reduced), runtime-detail visibility. Changes apply immediately; all reset on restart.
- Updated navigation registry: Home visible label → Dashboard; Settings → available.
- Added session-preferences, onboarding-state, dashboard, settings, accessibility, boundary, and layout tests. Total: 44 test files, 549 tests passing.
- Preserved native title bar, renderer sandbox, context isolation, typed IPC, nine route IDs, responsive shell, dark visual identity, shared components, and ForgeMind compatibility.
- Confirmed no persistent settings, browser storage, backend connection, database, provider credentials, model configuration, workspace creation, fake metrics, external package, or installer was added.

### Sovereign AI Studio Reusable Component Library

- Expanded `@sovereign/design-system` with 21 reusable React components: VisuallyHidden, Stack, Inline, Divider, Button, IconButton, Card, Badge, StatusBadge, Alert, Spinner, Skeleton, EmptyState, FormField, TextInput, TextArea, Select, Checkbox, Switch, Tabs, Dialog.
- Added component tokens (`components.css`), component CSS, TypeScript configuration, and public export entry point.
- Added React as a peer dependency — no new resolved external package.
- Migrated desktop shell to shared Card, StatusBadge, Button, EmptyState, and Stack components. Deleted local `foundation-card.tsx`.
- Added 12 new test files (394 total, all passing): exports, layout, button, status, feedback, form, tabs, dialog, keyboard, accessibility, style contract, and boundary tests.
- Preserved native title bar, renderer sandbox, context isolation, typed IPC, navigation behavior, and ForgeMind compatibility.
- Confirmed no new resolved external package, dashboard, onboarding, settings, backend, database, model, provider, agent, tool, memory, packaging, or installer was added.

### Sovereign AI Studio Dark Theme and Visual Identity

- Activated the private `@sovereign/design-system` workspace package (no external dependencies).
- Added centralized primitive, semantic, typography, spacing, sizing, radius, border, elevation, motion, layer, opacity, brand, and dark-theme CSS tokens using the `--sov-` prefix.
- Migrated desktop application styles from provisional hardcoded values to semantic design tokens.
- Applied `data-theme="dark"` at document root; added dark startup-background protection to prevent white flash.
- Added centralized dark scrollbars, text selection, focus ring, and reduced-motion behavior.
- Added brand rules, temporary monogram mark, and brand asset policy document.
- Added 8 new desktop test files (261 total): design-system package, token contract, dark-theme contract, WCAG contrast, hardcoded-value prevention, brand identity, motion contract, visual asset policy.
- Preserved native title bar, renderer sandbox, context isolation, typed IPC, navigation structure, responsive layout, and ForgeMind compatibility.
- Confirmed no external dependency, light theme, theme switcher, reusable component library, dashboard, settings, backend, database, model, provider, agent, tool, memory, packaging, or installer was added.

### Sovereign AI Studio Navigation and Workspace Layout

- Added the main desktop application shell with primary sidebar navigation, workspace header, page header with breadcrumbs, scrollable content viewport, status bar, and skip-to-content link.
- Added a typed navigation registry (single source of truth) with nine destinations: Home, Workspaces, Agents, Models, Knowledge, Tools, Model Lab, Activity, and Settings — organized into primary, development, and system groups.
- Added expanded (248px) and collapsed (72px) sidebar modes, session-only in-memory navigation state, active route indicators (`aria-current="page"`), accessible collapsed-item labels, document-title updates, and honest placeholder pages with future phase ownership.
- Added local inline SVG icons using `currentColor` — no icon dependency added.
- Added navigation-registry, navigation-state, sidebar, app-shell, keyboard-navigation, route-content, and layout-contract tests. Total: 180 desktop tests passing across 13 files.
- Preserved native OS title bar, renderer sandbox, context isolation, disabled Node integration, single approved IPC contract, and ForgeMind Studio unchanged.
- Confirmed no new dependencies, no backend, no database, no models, no providers, no agents, no design-system package, no dashboard functionality, no settings functionality, no packaging, and no installer were implemented.

### Sovereign AI Studio Desktop Foundation

- Added the first runnable Electron 43.1.0, React 19.2.7, TypeScript 6.0.3, and Vite 8.1.4 desktop application.
- Added isolated Electron main, preload, and React renderer process boundaries.
- Enabled renderer sandboxing, context isolation, disabled Node integration, web security on, native frame.
- Added allowlisted typed IPC bridge exposing only `getAppRuntimeInfo` on channel `sovereign:desktop:get-app-runtime-info`.
- Added navigation restrictions, window-open denial, permission denial by default, CSP meta tag, loopback-only dev server.
- Added minimal responsive dark foundation screen with loading, error, and runtime-information states.
- Added six foundation status cards honestly reflecting the unimplemented state.
- Added desktop tests: 70 passing across 6 test files (package contract, security policy, IPC contract, renderer component, build contract, renderer isolation).
- Added Vitest test runner, React Testing Library, jsdom for renderer tests.
- Added development launcher, clean utility, and build-verification utility.
- Updated root `package.json` with desktop workspace scripts.
- Confirmed 10 new decisions (SOV-DEC-169 through SOV-DEC-178).
- Preserved ForgeMind source, tests, configuration, dependencies, CLI, datasets, tokenizers, shards, checkpoints, and models.
- Confirmed no Python backend, database, model runtime, provider, agent, tool, memory, full navigation, design system, packaging, or installer was implemented.

### Sovereign AI Studio Local Development Bootstrap

- Pinned Node.js 26.6.0, pnpm 11.20.0, Python 3.14.6, uv 0.12.1, and pytest 9.1.1 as the Step 12 approved toolchain.
- Added `.node-version` (26.6.0) and `.python-version` (3.14.6) version declaration files.
- Added the private root Node workspace `package.json` with Corepack pnpm declaration and engine constraints.
- Added `pnpm-workspace.yaml` defining `apps/*` and `packages/*` workspace paths.
- Generated and committed `pnpm-lock.yaml` using pnpm 11.20.0.
- Added reserved non-package Python backend `services/sovereign-backend/pyproject.toml` with pytest dev dependency.
- Generated and committed `services/sovereign-backend/uv.lock` using uv 0.12.1 (7 packages: pytest + transitive deps).
- Added cross-platform bootstrap utility `scripts/bootstrap.py` (stdlib-only, read-only default, offline default).
- Added 78-test foundation test suite in `tests/foundation/` covering toolchain, workspace, configuration, manifests, secrets, legacy preservation, and bootstrap CLI.
- Foundation tests: 78 passed, 0 failed.
- Legacy ForgeMind tests: unchanged — 103 passed, 11 pre-existing failures, 9 skipped.
- Combined suite: 181 passed, 11 pre-existing failures (ForgeMind), 9 skipped.
- Confirmed 10 new decisions (SOV-DEC-159 through SOV-DEC-168).
- **Phase 2 engineering foundation is complete.**
- Confirmed that no Electron, React, TypeScript, FastAPI, Pydantic, SQLite, PyTorch, model runtime, provider, agent, tool, memory, plugin, MCP, packaging, or installer was implemented.

### Sovereign AI Studio Dependency and Version Management

- Selected pnpm (via Corepack) as the future Node workspace package manager.
- Selected uv with PEP 621 (`pyproject.toml`) as the future Python dependency manager.
- Defined Node version-specifier policy, pnpm workspace strategy, and renderer security rules.
- Defined Python version-specifier policy, optional dependency groups for AI runtimes, and provider SDK isolation.
- Defined toolchain-version policy for Node.js, pnpm, Python, and uv.
- Defined lockfile policy: committed, frozen-install CI, never manually edited, generated with approved tool version.
- Defined reproducibility levels R0–R5 and offline installation planning.
- Defined security review, license review, and provenance requirements for all new dependencies.
- Defined supply-chain incident response process.
- Defined dependency change workflow and proposal template.
- Defined optional, platform-specific, and hardware-accelerator dependency policy.
- Recorded the existing ForgeMind dependency baseline without modifying legacy dependency files.
- Confirmed 20 new decisions (SOV-DEC-139 through SOV-DEC-158).
- Confirmed that no package manager, dependency manifest, lockfile, dependency, update bot,
  vulnerability scanner, source code, desktop code, backend code, database, or provider SDK
  was configured or installed.

### Sovereign AI Studio Configuration and Environment Management

- Added safe development, test, and production configuration profiles (`config/profiles/`).
- Added non-secret environment templates (`.env.example`, `.env.test.example`).
- Added versioned environment-variable catalog (`config/environment-variables.json`) with 20 `SOVEREIGN_*` variables.
- Added JSON schemas: `runtime-config.schema.json` and `environment-variable-catalog.schema.json`.
- Added local override example (`config/local.example.json`).
- Defined configuration precedence (6-level hierarchy), security invariants, and forbidden overrides.
- Defined cross-platform path behavior, validation rules, error codes, and safe defaults.
- Defined secrets policy: forbidden locations, future OS credential manager storage, renderer isolation.
- Updated `.gitignore` to protect real environment files, local overrides, and Sovereign runtime state,
  while keeping `.env.example` and `.env.test.example` trackable.
- Updated `AGENTS.md` with configuration safety rules.
- Confirmed 20 new decisions (SOV-DEC-119 through SOV-DEC-138).
- Confirmed that no runtime configuration loader, dependency, package manager, desktop code,
  backend code, database, provider integration, credential store, or real secret was added.

### Sovereign AI Studio AI Agent Instructions

- Added the authoritative root `AGENTS.md` repository instructions — universal AI coding agent governance.
- Added concise `CLAUDE.md`, `CODEX.md`, and `GEMINI.md` provider compatibility entry point files.
- Added detailed AI agent operating manual (`AI_AGENT_OPERATING_MANUAL.md`) covering all roles,
  procedures, and operating rules.
- Added role-specific protocols: implementer, independent reviewer, UI/UX reviewer, security reviewer,
  testing agent, documentation agent, migration agent, and release agent.
- Added `MULTI_AGENT_COLLABORATION_RULES.md` — branch isolation, role separation, handoff protocol.
- Added `SCOPE_AND_STOP_CONDITIONS.md` — mandatory stop conditions and stop report format.
- Added reusable `STEP_EXECUTION_TEMPLATE.md`, `COMPLETION_REPORT_TEMPLATE.md`, and
  `REVIEW_REPORT_TEMPLATE.md` templates.
- Added `AI_AGENT_INSTRUCTIONS_MANIFEST.json` — machine-readable instruction system manifest.
- Defined instruction precedence: AGENTS.md > provider files > existing patterns.
- Defined required repository reading order for all agent types.
- Defined scope control, protected systems, baseline testing, inspect-before-edit, and
  prohibition against automatic next-step work.
- Confirmed 20 new decisions (SOV-DEC-099 through SOV-DEC-118).
- Added 20 AI agent governance requirements (SOV-AGI-001 through SOV-AGI-020).
- Updated all project manifests to current_step=9, next_step=10.
- Confirmed that no source code, dependencies, configuration tooling, coding-agent platform,
  UI, backend, database, model, agent, tool, memory, provider, migration, or external AI call
  was added or performed.

### Sovereign AI Studio Engineering Standards

- Defined the complete Sovereign AI Studio coding standards and architecture conventions (Phase 2 Step 8).
- Added 15 new engineering standard documents under `docs/sovereign/engineering/`:
  - `CODING_STANDARDS.md` — Universal principles, naming conventions, commit format, Git workflow, AI agent behavior
  - `PYTHON_ENGINEERING_STANDARDS.md` — Type hints, exceptions, async, file ops, PyTorch, structured logging
  - `TYPESCRIPT_REACT_ELECTRON_STANDARDS.md` — Strict TypeScript, React components, hooks, Electron process rules
  - `ARCHITECTURE_CONVENTIONS.md` — Layering rules, dependency direction, service and process boundaries
  - `API_IPC_AND_CONTRACT_STANDARDS.md` — Contract fields, error results, versioning, IPC preload rules
  - `ERROR_LOGGING_AND_OBSERVABILITY_STANDARDS.md` — Error categories, structured logging, correlation IDs
  - `SECURITY_AND_PRIVACY_CODING_STANDARDS.md` — Least privilege, input validation, secrets, privacy, local-only
  - `TESTING_AND_QUALITY_STANDARDS.md` — Test levels, regression rule, coverage expectations
  - `UI_UX_IMPLEMENTATION_STANDARDS.md` — Design system, interaction states, accessibility, visual regressions
  - `DATABASE_AND_MIGRATION_STANDARDS.md` — Schema versions, migrations, SQL parameterization, backup
  - `MODEL_AGENT_TOOL_AND_PROVIDER_STANDARDS.md` — Adapter protocols, agent manifests, tool permissions
  - `DEPENDENCY_AND_PACKAGE_STANDARDS.md` — Dependency approval, license compliance, security, circular deps
  - `DOCUMENTATION_AND_CHANGE_MANAGEMENT.md` — Docstrings, TODOs, breaking changes, changelog, ADRs
  - `CODE_REVIEW_AND_COMPLETION_REPORT_STANDARD.md` — Completion report template, reviewer checklist, AI agent rules
  - `ENGINEERING_STANDARDS_MANIFEST.json` — Machine-readable standards manifest with all rule sets
- Updated `MONOREPO_MANIFEST.json` — set `engineering_standards_defined: true`
- Updated `ARCHITECTURE_MANIFEST.json` — set `architecture_conventions_defined: true`
- Updated `MIGRATION_MANIFEST.json` — set `governance_standards_documented: true`
- Updated `VISION_MANIFEST.json` — set current_step=8, next_step=9
- Updated `PRODUCT_SCOPE_MANIFEST.json` — set current_step=8
- Confirmed 20 new decisions (SOV-DEC-079 through SOV-DEC-098).
- No source code, tests, configuration, dependencies, lint tools, formatters, build tooling,
  workspace manager, package manager, or application code was created or modified.

### Sovereign AI Studio Monorepo Structure

- Created the approved Sovereign AI Studio monorepo directory skeleton (Phase 2 Step 7).
- Added reserved boundaries for: `apps/desktop/` (Electron desktop), `services/sovereign-backend/`
  (Python AI backend), `packages/contracts/`, `packages/design-system/`, `packages/agent-manifests/`,
  `packages/tool-manifests/`, `packages/shared-config/`, `scripts/`, `tooling/`,
  cross-system `tests/` (integration, end-to-end, security, performance), `legacy/`, and
  `legacy/forgemind/` (ForgeMind future location — no source moved).
- Added engineering documentation: directory ownership, package boundaries, dependency direction
  rules, legacy root transition policy, and monorepo manifest.
- ForgeMind Studio remains fully operational at the repository root. No source was moved or copied.
- No source code, tests, configuration, dependencies, imports, CLI behavior, data, tokenizer
  files, shards, checkpoints, models, UI, backend, database, package manager, or build tooling
  was changed or implemented.
- Confirmed 13 new decisions (SOV-DEC-066 through SOV-DEC-078).

### Sovereign AI Studio Migration Roadmap

- Defined the incremental ForgeMind-to-Sovereign migration strategy for Phase 1 Step 6.
- Added compatibility classes (C0–C6), 16 migration waves, 6 gate types, adapter boundary
  definitions, dual-run validation rules, cutover criteria, rollback requirements (28 risks),
  and deprecation policy.
- Added detailed migration rules for CLI commands (30 commands), Python APIs, configuration
  schemas, datasets, tokenizers, shards, model configurations, checkpoints, training,
  inference, diagnostics, and test strategy.
- Added 8 migration ADRs (ADR-MIG-001 through ADR-MIG-008).
- Confirmed 15 new decisions (SOV-DEC-051 through SOV-DEC-065).
- Confirmed that no source code, repository structure, application code, database, adapter,
  artifact, model, data, UI, package, or installer was changed or created.
- **Phase 1 is complete.** Next: Phase 2, Step 7 — Sovereign AI Studio Monorepo Structure.

### Sovereign AI Studio Master Architecture

- Defined the desktop (Electron + React + TypeScript + Vite), backend (Python + FastAPI-compatible),
  model runtime adapter, provider gateway, Sovereign Core orchestration, agent manifests, tool
  sandbox, memory and RAG, storage, security, plugin/MCP, Model Lab integration, cross-platform,
  and packaging architecture for Phase 1 Step 5.
- Added 12 Architecture Decision Records (ADR-001 through ADR-012).
- Added architecture diagrams, trust boundaries, component ownership, risk register (25 risks),
  requirements mapping (126 P0 requirements), and a machine-readable architecture manifest.
- Confirmed 18 new architecture decisions (SOV-DEC-033 through SOV-DEC-050).
- Confirmed that no application code, desktop UI, backend service, database, agent, provider,
  model runtime, tool, memory store, migration, package, or installer was implemented.

### Sovereign AI Studio Product Scope

- Defined target users (seven personas), jobs to be done (18 jobs), and primary workflows
  (12 workflows) for Phase 1 Step 4.
- Defined internal alpha (Step 63), MVP (Step 70), advanced platform (Step 93), beta (Step 105),
  and version 1.0 (Step 110) release boundaries.
- Added measurable success criteria, mandatory release gates, non-goals, and requirements
  traceability (126 P0 requirements across 17 categories).
- Confirmed 14 new decisions (SOV-DEC-019 through SOV-DEC-032).
- Updated vision manifest, sovereign README, decision ledger, and root README.
- Confirmed that this step contains documentation only and does not implement architecture,
  application code, desktop UI, agents, providers, models, tools, memory, or migrations.

### Sovereign AI Studio Vision Rebaseline

- Established Sovereign AI Studio as the planned future local-first desktop AI platform
  (Phase 1, Step 3 — documentation only).
- Preserved ForgeMind Studio and NanoText-Core as the future Sovereign Model Lab foundation.
- Added product vision (`docs/sovereign/SOVEREIGN_AI_STUDIO_VISION.md`), product principles
  (`docs/sovereign/PRODUCT_PRINCIPLES.md`), identity and terminology
  (`docs/sovereign/IDENTITY_AND_TERMINOLOGY.md`), strategic capability map
  (`docs/sovereign/STRATEGIC_CAPABILITY_MAP.md`), decision ledger
  (`docs/sovereign/DECISION_LEDGER.md`), and machine-readable vision manifest
  (`docs/sovereign/VISION_MANIFEST.json`).
- Confirmed 18 confirmed decisions (SOV-DEC-001 through SOV-DEC-018) and 18 open questions.
- Updated root README with a future-platform direction section.
- No Sovereign application code, desktop UI, agent framework, provider integration,
  model behavior, data format, checkpoint format, CLI behavior, or dependency was
  implemented or changed in this step.

### Legacy Baseline

- Audited and preserved the ForgeMind Studio and NanoText-Core state before Sovereign AI Studio
  migration work begins. Audit date: 2026-08-03. Source commit: `8ff79929`.
- Added `docs/legacy/FORGEMIND_BASELINE_FREEZE.md` — baseline freeze record and restore guidance.
- Added `docs/legacy/FORGEMIND_COMPATIBILITY_CONTRACT.md` — migration compatibility contract.
- Added `docs/legacy/FORGEMIND_BASELINE_MANIFEST.json` — machine-readable baseline manifest.
- Added `docs/legacy/FORGEMIND_BASELINE_CHECKSUMS.sha256` — SHA-256 checksums for 55 critical
  tracked files.
- Created local annotated Git tag `forgemind-legacy-v0.1.0` on branch `legacy/forgemind-v0.1.0`.
- No source code, model behavior, tokenizer format, shard format, checkpoint format, CLI behavior,
  tests, configuration behavior, or UI functionality was intentionally changed in this step.

### Added

**Phase 1 — Foundation**
- Project workspace structure
- JSON config files (data, model, train, sample)
- Shared utility modules (console, errors, seed, paths, device)
- CLI boot behavior and status display

**Phase 2 — Data Pipeline**
- Text discovery and cleaning (`src/data_prep.py`)
- Custom BPE tokenizer training (`src/tokenizer_train.py`, `src/tokenizer_io.py`)
- Binary token shard generation (`src/shard_writer.py`)
- NumPy memmap batch loading (`src/dataset.py`)

**Phase 3 — Model Architecture**
- `LocalForgeConfig` — validated model configuration
- `CausalSelfAttention` — SDPA and manual backends
- `MLP` and `TransformerBlock` modules
- `LocalForgeSLM` — full decoder-only Transformer
- Forward pass, logits, and cross-entropy loss

**Phase 4 — Training Engine**
- Training setup validation (`src/train.py`)
- Real local training loop with gradient accumulation
- Cosine LR schedule with linear warmup
- Validation loop with overfitting warnings
- Latest and best checkpoint saving
- Optional safetensors model export
- Resume training from checkpoint
- JSONL training and validation logs (`src/checkpoint.py`)

**Phase 5 — Inference**
- Inference setup and checkpoint loading (`src/inference.py`)
- Greedy autoregressive generation
- Temperature, top-k, top-p, repetition penalty sampling
- Streaming output with typewriter delay
- Local interactive prompt mode

**Phase 6 — Diagnostics**
- Unified control dashboard (`src/diagnostics.py`)
- Deep health checks (config, tokenizer, shards, checkpoints, logs)
- Safe repair suggestions with risk levels and manual steps
- Optional local diagnostics export (JSON and Markdown)

**Phase 7 — Testing and Hardening**
- Pytest foundation with safe artifact skips (`tests/`)
- Core smoke tests, model forward tests, CLI tests
- Local test runner (`src/test_runner.py`)
- `CliUsageError`, `MissingArtifactError`, `SafeModeError` error classes
- CLI argument conflict validation (`src/cli_safety.py`)
- Interactive mode terminal guard
- Clean error display with optional `--debug` traceback
- Release documentation and packaging preparation (`src/release_prep.py`)
- `docs/COMMAND_MAP.md`, `docs/PACKAGING_GUIDE.md`, `docs/RELEASE_CHECKLIST.md`
- `docs/OFFLINE_USAGE.md`, `docs/SAFETY_AND_PRIVACY.md`, `docs/CHANGELOG.md`

### Changed

- `format_exception_message()` now returns clean message without class prefix
- All CLI commands use structured error handling with recovery hints
- Main routing order reorganized for clarity

### Safety

- No telemetry added
- No cloud API calls
- No pretrained model downloads
- All paths are project-relative
- Raw tracebacks only shown with `--debug`

### Not Included Yet

- Python package build (`python -m build`)
- Installer creation
- Release zip archive
- PyPI publishing
- GitHub Release publishing
- GUI or web dashboard
- Benchmark suite
- VRAM estimator
- Automatic repair execution
- Chat memory / conversation history
- Training curve analysis
