# ForgeMind Studio Legacy Compatibility Contract

> **Document type:** Migration compatibility contract
> **Baseline tag:** `forgemind-legacy-v0.1.0`
> **Source commit:** `8ff79929a5247ed72961148d99013f4d9d61a47e`
> **Branch:** `legacy/forgemind-v0.1.0`
> **Purpose:** Define the behaviors, formats, and interfaces that future Sovereign AI Studio
> work must preserve or migrate deliberately and with explicit approval.

---

## 1. Compatibility Principles

All future Sovereign AI Studio development that touches ForgeMind Studio or NanoText-Core
components must follow these principles:

- **No silent breaking changes** — every breaking change must be explicitly documented
- **No undocumented schema changes** — checkpoint, shard, tokenizer, and config schemas
  must only change with a written migration proposal
- **No hidden data migration** — existing user data must not be silently transformed
- **No automatic checkpoint conversion** — users must explicitly consent to format changes
- **No tokenizer replacement without validation** — a replacement tokenizer must pass
  all existing encode/decode compatibility tests before deployment
- **No CLI command removal without compatibility handling** — deprecated commands must
  issue deprecation warnings before removal; removal requires a migration guide
- **No weakening of offline operation** — all core functionality must remain fully local
- **No silent cloud dependency** — no feature may silently require network access
- **No test deletion to hide regressions** — failing tests must be fixed, not removed

---

## 2. CLI Compatibility

The following commands are registered in `main.py` as verified in the Step 1 audit.

### Preserve Exactly

| Command | Evidence | Notes |
|---|---|---|
| `--help` | Verified working (exit 0) | argparse built-in |
| `--version` | Verified working (exit 0) | Returns version table |
| `--mode prepare-data` | Registered, implemented | Full data pipeline |
| `--mode train` | Registered, implemented | Training loop |
| `--mode sample` | Registered, implemented | Generation |
| `--mode diagnostics` | Registered, implemented | Dashboard alias |
| `--resume-training` | Registered, implemented | Resume from checkpoint |
| `--seed INT` | Registered, implemented | Global seed |
| `--device` | Registered, implemented | Device summary |
| `--debug` | Registered, implemented | Raw traceback mode |
| `--train-iters N` | Registered, implemented | Override max iters |

### Preserve Through Adapter

| Command | Adapter Approach |
|---|---|
| `--status` | Serve readiness data as structured JSON to desktop frontend |
| `--dashboard` | Serve dashboard data as structured JSON to desktop frontend |
| `--health-check` | Expose as a health-check endpoint in local Python backend |
| `--repair-plan` | Expose as structured repair-plan response |
| `--export-diagnostics` | Expose as a managed export job |
| `--check-config` | Expose as config-validation endpoint |
| `--check-model` | Expose as model-check endpoint |
| `--check-training-setup` | Expose as training-readiness endpoint |
| `--check-inference` | Expose as inference-readiness endpoint |
| `--check-full-model` | Expose as forward-pass smoke test |
| `--generate` | Expose as single-shot generation endpoint |
| `--interactive` | Wrap in streaming WebSocket for desktop UI |
| `--run-tests` | Expose as managed test job |
| `--release-prep` | Expose as release-readiness check |

### Unsafe or Incomplete (must not be silently removed)

| Command | Issue | Recommended Action Before Migration |
|---|---|---|
| `--health-check` | `NameError: run_deep_health_checks` — broken CLI path | Fix in Phase 1 Step 3 before wrapping in Sovereign |
| `--status`, `--dashboard`, `--device`, `--check-config`, `--release-prep` | `UnicodeEncodeError` on Windows charmap | Fix in Phase 1 Step 3 — set `PYTHONUTF8=1` |

### Exit Code Contract

- Exit code `0` = success or graceful completion
- Exit code non-zero = error or failure
- This contract must be preserved in all adapter layers

---

## 3. Configuration Compatibility

### Config Files

| File | Location | Required | Schema Version |
|---|---|---|---|
| `data_config.json` | `config/` | Yes | Unversioned (v0.1.0 baseline) |
| `model_config.json` | `config/` | Yes | Unversioned (v0.1.0 baseline) |
| `train_config.json` | `config/` | Yes | Unversioned (v0.1.0 baseline) |
| `sample_config.json` | `config/` | Yes | Unversioned (v0.1.0 baseline) |

### Required Fields (must not be silently removed)

**data_config.json:** `input_dir`, `processed_dir`, `shard_dir`, `clean_corpus_path`,
`tokenizer_path`, `metadata_path`, `train_bin_path`, `val_bin_path`, `encoding`,
`file_extensions`, `train_ratio`, `vocab_size`, `tokenizer_type`, `special_tokens`

**model_config.json:** `vocab_size`, `block_size`, `n_layer`, `n_head`, `n_embd`,
`dropout`, `bias`, `tie_weights`, `attention_backend`, `mlp_ratio`, `activation`

**train_config.json:** `batch_size`, `gradient_accumulation_steps`, `learning_rate`,
`min_learning_rate`, `max_iters`, `eval_interval`, `eval_iters`, `grad_clip`,
`checkpoint_dir`, `latest_checkpoint_path`, `best_checkpoint_path`,
`save_safetensors_if_available`, `resume_from_checkpoint`, `resume_checkpoint_path`

**sample_config.json:** `checkpoint_path`, `tokenizer_path`, `prompt`, `interactive_mode`,
`max_new_tokens`, `temperature`, `top_k`, `top_p`, `repetition_penalty`,
`stream_output`, `stop_on_eos`, `eos_token`, `bos_token`, `random_seed`

### Path Convention

All paths in config files must be **relative to the project root**. Absolute paths are
actively rejected by `data_prep.resolve_project_path()` and equivalent functions.

### Validation Behavior

- `config_loader.validate_basic_config_consistency()` — cross-config checks (vocab_size match, n_embd divisible by n_head, train_ratio range, temperature > 0, top_p range)
- `LocalForgeConfig.__post_init__()` — model-config structural validation
- `train.validate_training_config()` — training-config validation
- `inference.validate_sample_config()` — sample-config validation

These validators must remain callable and must raise the existing exception types.

---

## 4. Tokenizer Compatibility

| Aspect | Baseline Value |
|---|---|
| Algorithm | Byte-Pair Encoding (BPE) |
| Library | HuggingFace `tokenizers` >= 0.15.0 |
| Serialization format | HuggingFace JSON (`tokenizer.save()` / `Tokenizer.from_file()`) |
| File location | `data/processed/tokenizer.json` (relative) |
| Pre-tokenizer | `ByteLevel(add_prefix_space=False)` |
| Decoder | `ByteLevelDecoder` |
| Vocabulary size | 16,000 (configurable via `data_config.vocab_size`) |
| Token dtype | `uint16` for vocab ≤ 65,535; `uint32` otherwise |
| Special tokens | `<pad>` (ID 0), `<unk>` (ID 1), `<bos>` (ID 2), `<eos>` (ID 3) |
| Unknown token | `<unk>` |
| EOS behavior | Generation stops when `<eos>` is produced (configurable via `stop_on_eos`) |

**Compatibility requirement:** Any replacement or upgraded tokenizer must:
1. Preserve the special token strings and their assigned IDs
2. Be saved in HuggingFace JSON format loadable by `tokenizer_io.load_tokenizer()`
3. Pass encode/decode round-trip tests equivalent to `test_tokenizer_helpers.py`
4. Have a matching `vocab_size` in both `data_config.json` and `model_config.json`

---

## 5. Dataset and Shard Compatibility

| Aspect | Baseline Value |
|---|---|
| Input format | UTF-8 `.txt` files in `data/input/` |
| Corpus output | `data/processed/corpus_clean.txt` — UTF-8, paragraph-separated |
| Shard format | Raw flat binary token IDs — no headers, no metadata, no pickle |
| Shard dtype | `uint16` (vocab_size=16,000) |
| Train shard | `data/shards/train.bin` |
| Val shard | `data/shards/val.bin` |
| Metadata | `data/shards/meta.json` — format field must be `"raw_token_id_binary"` |
| Train ratio | 0.9 (90% train, 10% val) |
| Sequence construction | `x = data[s:s+block_size]`, `y = data[s+1:s+block_size+1]` |
| Loading method | `numpy.memmap` — read-only, disk-resident |

**Required meta.json fields:** `format`, `train_bin_path`, `val_bin_path`, `tokenizer_path`,
`vocab_size`, `dtype`, `total_tokens`, `train_tokens`, `val_tokens`, `train_ratio`,
`block_size`, `special_token_ids`

---

## 6. Model Compatibility

| Aspect | Baseline Value |
|---|---|
| Model class | `LocalForgeSLM` (in `src/model.py`) |
| Config class | `LocalForgeConfig` (dataclass, validated in `__post_init__`) |
| Architecture | Decoder-only Transformer |
| Forward signature | `forward(idx: Tensor[B,T], targets: Optional[Tensor[B,T]]) → (logits[B,T,V], loss or None)` |
| Vocabulary size | 16,000 |
| Context length | 256 tokens (`block_size`) |
| Embedding dim | 512 (`n_embd`) |
| Layers | 8 (`n_layer`) |
| Heads | 8 (`n_head`) |
| MLP ratio | 4 (hidden dim = 2,048) |
| Normalization | Pre-LayerNorm |
| Weight tying | `lm_head.weight = token_embedding.weight` |
| Attention | SDPA (`is_causal=True`) with manual masked fallback |

**Compatibility requirements:**
- `LocalForgeConfig` field names must not be renamed without migration
- `LocalForgeSLM.forward()` signature must not change without version bump
- Weight tying must be handled correctly in all state-dict save/load operations
- `vocab_size` must always match between model config and tokenizer

---

## 7. Checkpoint Compatibility

| Aspect | Baseline Value |
|---|---|
| File format | PyTorch `.pt` (torch.save / torch.load) |
| Schema version | `checkpoint_version: 1` |
| Model-only export | Optional `.safetensors` (model weights only, no optimizer state) |

### Required Payload Keys

`project_name`, `engine_name`, `checkpoint_version`, `created_at`, `iteration`,
`next_iteration`, `train_loss`, `val_loss`, `best_val_loss`, `tokens_seen`,
`model_state_dict`, `optimizer_state_dict`, `scaler_state_dict`, `train_config`,
`model_config`, `extra`

### Resume Behavior

- `checkpoint_version` must be checked before loading
- `model_state_dict` applied via `model.load_state_dict()`
- `optimizer_state_dict` applied via `optimizer.load_state_dict()`
- Optimizer tensors moved to device after load
- `next_iteration = iteration + 1` — enforced by `validate_checkpoint_payload()`

### Known Limitation

Random state (`torch.get_rng_state()`) is not saved. Exact training trajectory
reproducibility after resume is not guaranteed.

### Security Note

`torch.load()` is currently called without `weights_only=True`. Must be remediated
before Sovereign AI Studio loads external or user-supplied checkpoint files (SEC-01, SEC-02).

---

## 8. Inference Compatibility

| Aspect | Baseline Value |
|---|---|
| Checkpoint requirement | `.pt` or `.safetensors` at `sample_config.checkpoint_path` |
| Tokenizer requirement | `tokenizer.json` at `sample_config.tokenizer_path` |
| Prompt handling | Encoded via `encode_text()`, left-cropped to `block_size` if needed |
| Context truncation | Controlled by `context_window_crop` (default: `true`) |
| Generation modes | Greedy, temperature, top-k, top-p, repetition penalty |
| Streaming | Token-by-token to stdout with configurable delay |
| Interactive mode | TTY guard enforced — requires real terminal |
| Stop conditions | `<eos>` token (configurable) + `max_new_tokens` hard cap |
| State mutation | None — `torch.no_grad()` throughout generation |
| History | Not saved — no conversation history file written |

---

## 9. Diagnostics Compatibility

| Command | Status | Expected Behavior |
|---|---|---|
| `--dashboard` / `--mode diagnostics` | Implemented (broken Windows charmap) | Read-only project status tables |
| `--health-check` | Broken (`NameError: run_deep_health_checks`) | Deep config/tokenizer/shard/checkpoint checks |
| `--repair-plan` | Implemented | Priority-sorted read-only repair suggestions |
| `--export-diagnostics` | Implemented | Write JSON + Markdown to `reports/diagnostics/` |

**Exit code contract:** All diagnostics commands must exit 0 on success.
**Side-effect contract:** Dashboard and health-check must not write any files.
**Export contract:** Export writes only to `reports/diagnostics/` (correctly in `.gitignore`).

---

## 10. Test Compatibility

The following test modules must continue to pass after any migration step:

| Module | Tests | Step 1 Result | Preservation Priority |
|---|---|---|---|
| `test_checkpoint_helpers.py` | 7 | 7 passed | Critical |
| `test_cli_safety.py` | 20 | 20 passed | Critical |
| `test_config_loader.py` | 5 | 5 passed | Critical |
| `test_device.py` | 4 | 4 passed | High |
| `test_diagnostics_helpers.py` | 14 | 14 passed | High |
| `test_error_hardening.py` | 15 | 15 passed | High |
| `test_imports.py` | 3 | 3 passed | Critical |
| `test_model_config.py` | 5 | 5 passed | Critical |
| `test_model_forward.py` | 4 | 4 passed | Critical |
| `test_paths.py` | 6 | 6 passed | Critical |
| `test_release_prep.py` | 14 | 14 passed | Medium |
| `test_dataset_helpers.py` | 4 | 4 skipped (no artifacts) | High once artifacts exist |
| `test_tokenizer_helpers.py` | 5 | 5 skipped (no artifacts) | Critical once artifacts exist |
| `test_cli_smoke.py` | 17 | 6 passed, 11 failed (pre-existing) | Fix before migration |

**Test isolation contract:** Tests must never write to real project config, data, shard,
checkpoint, or log files. `tmp_path` must be used for all file-writing tests.
Artifact-dependent tests must skip gracefully when artifacts are absent.

---

## 11. Offline and Privacy Compatibility

All of the following must be preserved in every future Sovereign AI Studio phase:

| Requirement | Evidence |
|---|---|
| Local operation — no internet required | No network calls found in static inspection |
| No telemetry | No telemetry code found in any source module |
| No automatic upload of user data | Confirmed by static inspection |
| No unapproved model download | No download code found |
| No unapproved cloud API use | No cloud API calls found |
| Prompts not logged to disk | `run_interactive_prompt_mode()` — stdout only, no log writes |
| User data excluded from public distribution | `.gitignore` correctly excludes `data/processed/*`, `data/shards/*` |
| Checkpoints excluded from public distribution | `.gitignore` correctly excludes `checkpoints/*` |

---

## 12. Allowed Future Change Process

Any breaking change to a preserved interface or format must follow this process:

1. **Written migration proposal** — describe what changes and why
2. **Impact analysis** — list all affected modules, tests, config files, and user workflows
3. **Versioned schema** — increment `checkpoint_version` or add a schema version field
4. **Compatibility tests** — add tests that verify old and new formats interoperate
5. **Backup or rollback path** — document how to recover if the migration fails
6. **User approval** — project owner must explicitly approve before execution
7. **Documentation update** — update README, COMMAND_MAP, TRAINING_GUIDE, or CHANGELOG
8. **Changelog entry** — record the breaking change with version and date

---

## 13. Baseline Reference

| Field | Value |
|---|---|
| **Legacy branch** | `legacy/forgemind-v0.1.0` |
| **Source commit** | `8ff79929a5247ed72961148d99013f4d9d61a47e` |
| **Annotated tag** | `forgemind-legacy-v0.1.0` (local only) |
| **Baseline date** | 2026-08-03 |
| **Compare against baseline** | `git diff forgemind-legacy-v0.1.0..HEAD --name-status` |
