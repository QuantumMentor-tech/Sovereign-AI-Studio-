# ForgeMind Studio Legacy Baseline Freeze

> **Document type:** Legacy preservation record
> **Created by:** Sovereign AI Studio Phase 1, Step 2 — Legacy Baseline Freeze and Version Tag
> **Status:** Frozen — do not modify this document after the baseline tag is applied

---

## 1. Purpose

This document preserves the audited state of ForgeMind Studio and its internal engine NanoText-Core
immediately before Sovereign AI Studio migration, rebranding, desktop development, agent framework
integration, or architectural restructuring begins.

The baseline recorded here is the single authoritative reference point for:

- Recovering the exact pre-migration working state of ForgeMind Studio
- Comparing any future change against a trusted known-good state
- Measuring checkpoint, tokenizer, configuration, shard, and CLI compatibility
- Detecting regressions introduced during Sovereign AI Studio development
- Restoring legacy behavior if a migration step causes damage
- Preventing future agents or developers from silently rewriting project history
- Giving the project owner a clear rollback reference at any future point

ForgeMind Studio is **not** being discarded. Its data pipeline, custom BPE tokenizer, NanoText-Core
Transformer model, training system, checkpoint logic, inference flow, diagnostics, tests, and release
tooling will later become the Model Lab foundation of Sovereign AI Studio.

---

## 2. Project Identity

| Field | Value |
|---|---|
| **Project Name** | ForgeMind Studio |
| **Internal Engine Name** | NanoText-Core |
| **Project Type** | Offline Local SLM Toolkit and Developer CLI Application |
| **Primary Language** | Python |
| **Core AI Framework** | PyTorch |
| **Tokenizer** | Custom local BPE tokenizer (HuggingFace `tokenizers` library) |
| **Model Type** | Scratch Transformer decoder language model |
| **Primary Interface** | Command-line interface (argparse + Rich terminal output) |
| **Target Platforms** | Windows, macOS, Linux |
| **Operation Mode** | Local and offline — no cloud APIs, no telemetry |
| **Current Phase** | Phase 7, Step 27 — Release Documentation and Packaging Prep |
| **Project Version** | 0.1.0 |
| **License** | MIT |
| **Future Role** | Sovereign Model Lab — model development and scratch-model research foundation |

---

## 3. Baseline Identity

| Field | Value |
|---|---|
| **Version** | 0.1.0 |
| **Version Source** | `pyproject.toml` → `version = "0.1.0"` (confirmed consistent with `main.py` `PROJECT_VERSION`) |
| **Baseline Date** | 2026-08-03 |
| **Source Audit Commit** | `8ff79929a5247ed72961148d99013f4d9d61a47e` |
| **Baseline Commit** | see annotated tag `forgemind-legacy-v0.1.0` |
| **Legacy Branch** | `legacy/forgemind-v0.1.0` |
| **Annotated Tag** | `forgemind-legacy-v0.1.0` |
| **Tag Type** | Annotated (not lightweight) |
| **Tag Pushed to Remote** | No — local only |
| **Working Tree Clean at Freeze** | Yes — confirmed by `git status --short` |
| **Python Version** | 3.14.6 (CPython, 64-bit) |
| **Operating System** | Windows 11, PowerShell |
| **Git Version** | 2.55.0.windows.2 |

---

## 4. Step 1 Audit Reference

The Phase 1 Step 1 audit was completed on 2026-08-03 and produced the report:
`PHASE1_STEP1_AUDIT_REPORT.md` (located one level above the repository root).

**Audit status:** Complete
**Final readiness decision:** Ready for Phase 1 Step 2 — with warnings

### Step 1 Test Summary

| Metric | Value |
|---|---|
| Collected | 123 |
| Passed | 103 |
| Failed | 11 (all pre-existing, all documented) |
| Skipped | 9 (graceful — tokenizer and shard artifacts not generated) |
| Xfailed | 0 |
| Xpassed | 0 |
| Errors | 0 |
| Warnings | 1 (`PytestUnknownMarkWarning` for unregistered `@pytest.mark.slow`) |

### Step 2 Test Verification (pre-commit)

| Metric | Step 1 | Step 2 | Match |
|---|---|---|---|
| Collected | 123 | 123 | ✓ |
| Passed | 103 | 103 | ✓ |
| Failed | 11 | 11 | ✓ |
| Skipped | 9 | 9 | ✓ |

No regression. Baseline test state confirmed identical to Step 1.

### Known Blockers Resolved in Step 2

- **No Git repository** — resolved: `git init` performed, initial commit `8ff79929` created.

### Known Blockers Carried Forward (unresolved, documented)

- `--health-check` CLI path broken: `NameError: name 'run_deep_health_checks'` in `src/diagnostics.py`
- Windows Unicode failures: `charmap` codec cannot encode emoji — affects 9 of 11 failing CLI smoke tests
- `torch.load()` without `weights_only=True` in `src/checkpoint.py` and `src/inference.py`
- Traceback leakage in `main.py` error handler when `UnicodeEncodeError` propagates inside except block
- No version pinning in `requirements.txt`

---

## 5. Preserved Functional Areas

The following areas are structurally present and documented in the Step 1 audit.
Status reflects Step 1 evidence — not new execution in Step 2.

| Area | Evidence Source | Status |
|---|---|---|
| CLI boot (`--help`, `--version`) | Test `test_imports.py`, `test_cli_smoke.py` | Verified working |
| Configuration loading (all 4 JSON configs) | `test_config_loader.py`, `test_paths.py` | Verified working |
| Path management (`src/paths.py`, `PROJECT_ROOT`) | `test_paths.py` | Verified working |
| Device detection CUDA/MPS/CPU (`src/device.py`) | `test_device.py` | Verified working |
| Custom BPE tokenizer training (`src/tokenizer_train.py`) | Static inspection + `test_tokenizer_helpers.py` (skipped — no artifact) | Implemented, not executed |
| Tokenizer I/O (`src/tokenizer_io.py`) | Static inspection | Implemented, not executed |
| Text cleaning pipeline (`src/data_prep.py`) | Static inspection | Implemented, not executed |
| Binary shard generation (`src/shard_writer.py`) | Static inspection | Implemented, not executed |
| NumPy memmap dataset loading (`src/dataset.py`) | `test_dataset_helpers.py` (skipped — no artifact) | Implemented, not executed |
| NanoText-Core model config (`LocalForgeConfig`) | `test_model_config.py` — 5/5 passed | Verified working |
| Causal self-attention (`CausalSelfAttention`) | `test_model_forward.py` — 4/4 passed | Verified working |
| Transformer blocks + MLP (`TransformerBlock`, `MLP`) | `test_model_forward.py` | Verified working |
| Full model forward pass (`LocalForgeSLM`) | `test_model_forward.py` — loss finite, shapes correct | Verified working |
| Cross-entropy loss | `test_model_forward.py` | Verified working |
| Training loop (`src/train.py`) | Static inspection | Implemented, not executed |
| Validation loop | Static inspection | Implemented, not executed |
| Checkpoint save/load/resume (`src/checkpoint.py`) | `test_checkpoint_helpers.py` — 7/7 passed | Verified (logic) |
| Cosine LR schedule with warmup | Static inspection | Implemented, not executed |
| Gradient accumulation + AMP | Static inspection | Implemented, not executed |
| Local inference setup (`src/inference.py`) | Static inspection | Implemented, not executed |
| Temperature / top-k / top-p / rep-penalty sampling | Static inspection | Implemented, not executed |
| Streaming output + typewriter delay | Static inspection | Implemented, not executed |
| Interactive prompt mode (TTY-guarded) | Static inspection | Implemented, not executed |
| Unified control dashboard (`src/diagnostics.py`) | `test_diagnostics_helpers.py` — 14/14 passed (logic) | Implemented, broken on Windows charmap |
| Deep health checks | Confirmed broken (`NameError: run_deep_health_checks`) | Present but broken |
| Safe repair suggestions | `test_diagnostics_helpers.py` — logic tests pass | Verified (logic) |
| Diagnostics export (JSON + Markdown) | Static inspection | Implemented, not executed |
| CLI safety validation (`src/cli_safety.py`) | `test_cli_safety.py` — 20/20 passed | Verified working |
| Error class hierarchy (`src/errors.py`) | `test_error_hardening.py` — 15/15 passed | Verified working |
| Test runner (`src/test_runner.py`) | `test_imports.py` | Verified working |
| Release preparation (`src/release_prep.py`) | `test_release_prep.py` — 14/14 passed | Verified (logic) |
| Offline operation | No network calls detected in static inspection | Verified |
| No telemetry | No telemetry code found in static inspection | Verified |

---

## 6. Known Limitations

The following issues are documented exactly as found. None were fixed in Step 2.

1. **`--health-check` CLI path broken** — `src/diagnostics.py` `main()` calls `run_deep_health_checks()` which is not accessible at that call site. `NameError` confirmed by test execution. Affects: `python main.py --health-check` and `python -m src.diagnostics --health`.

2. **Windows Unicode encoding failure** — Python 3.14 on Windows uses `charmap` codec for stdout by default. Rich panels containing emoji cause `UnicodeEncodeError`. Affects all Rich emoji output. Fix: set `PYTHONUTF8=1` or `PYTHONIOENCODING=utf-8` before running. Affects 9 of 11 failing CLI smoke tests.

3. **Traceback leakage in error handler** — A secondary `UnicodeEncodeError` propagates inside the `except` block in `main.py`, producing a raw traceback even in non-debug mode. Affects: `test_conflicting_actions_fail_cleanly`, `test_train_iters_without_mode_train_fails_cleanly`.

4. **`torch.load()` without `weights_only=True`** — Present in `src/checkpoint.py` and `src/inference.py`. Pickle-based deserialization of `.pt` files could execute arbitrary code from untrusted sources. Low practical risk for locally-generated checkpoints only.

5. **Checkpoint random state not preserved** — `torch.get_rng_state()` is not saved in the checkpoint payload. Exact training trajectory cannot be reproduced after resume.

6. **No version pinning** — All `requirements.txt` entries use `>=` minimum version constraints. No lock file exists.

7. **`@pytest.mark.slow` not registered** — Causes `PytestUnknownMarkWarning` on every test run.

8. **README stale content** — "Project Status" table references Phase 6 Step 21; folder tree shows only original Phase 1 `src/` modules. The project is at Phase 7 Step 27 with 19 source modules.

9. **No macOS/Linux launcher** — `run.bat` is Windows-only. No `run.sh` equivalent exists.

10. **No `[project.scripts]` entry point** — `pyproject.toml` does not define console scripts. Cannot install as a CLI tool from a wheel.

---

## 7. Baseline Rules

Future Sovereign AI Studio work must compare against tag `forgemind-legacy-v0.1.0` before changing any of the following:

- Public CLI command names (e.g., `--mode train`, `--generate`, `--interactive`)
- Configuration file schemas (`data_config.json`, `model_config.json`, `train_config.json`, `sample_config.json`)
- Tokenizer format (HuggingFace BPE JSON, special tokens `<pad>/<unk>/<bos>/<eos>`)
- Dataset shard format (`train.bin`/`val.bin` raw binary, `meta.json` schema)
- Checkpoint schema (`checkpoint_version=1`, all required payload keys)
- Model configuration (`LocalForgeConfig` field names and types)
- Test contracts and isolation rules
- Offline operation guarantees
- Privacy behavior (no telemetry, no cloud, no logging of prompts)

Any change to these areas requires a written migration proposal, impact analysis, versioned schema,
compatibility tests, backup/rollback path, user approval, documentation update, and changelog entry.

---

## 8. Restore Guidance

To inspect the baseline at any future point, use these read-only Git commands:

```bash
# View the tag annotation and metadata
git show forgemind-legacy-v0.1.0 --no-patch

# View the full baseline commit
git show forgemind-legacy-v0.1.0

# View the baseline commit log
git log forgemind-legacy-v0.1.0 --oneline

# Compare current state against the baseline
git diff forgemind-legacy-v0.1.0..HEAD

# List files changed since the baseline
git diff forgemind-legacy-v0.1.0..HEAD --name-status

# Check which branches contain the baseline tag
git branch --contains forgemind-legacy-v0.1.0

# Switch to the legacy branch (read-only inspection)
git switch legacy/forgemind-v0.1.0
```

> **Note:** No destructive recovery instructions (`git reset --hard`, `git clean -fd`) are included
> here. A controlled restoration procedure will be defined in a future backup and recovery step if needed.

---

## 9. Remote Status

The branch `legacy/forgemind-v0.1.0` and tag `forgemind-legacy-v0.1.0` created by this step are
**local only**. They have not been pushed to any remote repository.

Pushing, mirroring, or uploading the baseline requires separate explicit approval from the project owner.

---

## 10. Approval Record

| Field | Value |
|---|---|
| **Step 1 Audit Approved** | Yes — project owner proceeded to Step 2 |
| **Step 1 Audit Document** | `PHASE1_STEP1_AUDIT_REPORT.md` |
| **Step 1 Final Decision** | Ready for Phase 1 Step 2 — with warnings |
| **Step 2 Execution Date** | 2026-08-03 |
| **Step 2 Performed By** | Sovereign AI Studio Phase 1 Migration Agent |
| **Project Owner Approval Required Before Step 3** | Yes — do not proceed to Phase 1 Step 3 without owner review |
