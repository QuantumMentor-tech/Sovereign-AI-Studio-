# CLI and API Compatibility

> **Status:** Confirmed for Phase 1 Step 6
> Based on Phase 1 Step 1 audit. All audited commands are C0 until replacement passes Gate E.

---

## 1. CLI Compatibility Rules

- Existing commands must continue to work during migration
- Commands must not silently change semantics
- Output intended for machines should become versioned in future phases
- Human-readable output changes require snapshot review before deployment
- Exit-code changes are breaking changes (C3)
- Argument renames require aliases and deprecation warnings first
- Removed commands require a published migration path before removal

---

## 2. CLI Command Compatibility Table

| Command | Arguments | Exit Code | Output Category | Future Destination | Compat Class | Adapter Strategy | Migration Phase |
|---|---|---|---|---|---|---|---|
| `python main.py` (default) | None | 0 | Human-readable (Rich) | Sovereign CLI default boot | C0 → C1 | Preserve; new Sovereign boot wraps | Phase 2/15 |
| `python main.py --help` | None | 0 | Human-readable | Sovereign CLI help | C0 | Preserve | Phase 2 |
| `python main.py --version` | None | 0 | Human-readable (no emoji) | Sovereign CLI version | C0 | Preserve | Phase 2 |
| `python main.py --status` | None | 0 | Human-readable (Rich — emoji fails on Windows charmap) | Sovereign status endpoint | C0 → C1 | Fix charmap issue in Phase 2; Sovereign backend serves structured status | Phase 2/4 |
| `python main.py --check-config` | None | 0 | Human-readable | Config validation service | C0 → C1 | Preserve; Sovereign config service extends | Phase 4 |
| `python main.py --check-model` | None | 0 | Human-readable | Model config check service | C0 → C1 | Preserve via adapter | Phase 15 |
| `python main.py --check-attention` | None | 0 | Human-readable | Model Lab diagnostics | C0 → C1 | Preserve via adapter | Phase 15 |
| `python main.py --check-blocks` | None | 0 | Human-readable | Model Lab diagnostics | C0 → C1 | Preserve via adapter | Phase 15 |
| `python main.py --check-full-model` | None | 0 | Human-readable | Model Lab diagnostics | C0 → C1 | Preserve via adapter | Phase 15 |
| `python main.py --check-training-setup` | None | 0 | Human-readable | Training job service | C0 → C1 | Preserve via adapter | Phase 15 |
| `python main.py --check-validation` | None | 0 | Human-readable | Training job service | C0 → C1 | Preserve via adapter | Phase 15 |
| `python main.py --check-checkpoints` | None | 0 | Human-readable | Checkpoint registry | C0 → C1 | Preserve via adapter | Phase 15 |
| `python main.py --check-inference` | None | 0 | Human-readable | Inference service | C0 → C1 | Preserve via adapter | Phase 15 |
| `python main.py --generate` | None | 0 | Generated text (artifact-dependent) | Inference service | C0 → C1 | Preserve via adapter | Phase 15 |
| `python main.py --interactive` | None | 0 | Interactive (TTY-required) | Model Lab UI + CLI coexistence | C0 → C1 | Preserve CLI path; desktop wrapper later | Phase 15 |
| `python main.py --dashboard` | None | 0 | Human-readable (Rich — emoji fails on Windows) | Diagnostics service | C0 → C1 | Fix charmap; Sovereign diagnostics UI wraps | Phase 4/15 |
| `python main.py --health-check` | None | 0 | Human-readable | Diagnostics service | C0 → C1 | Fix NameError; preserve underlying logic via adapter | Phase 2/15 |
| `python main.py --repair-plan` | None | 0 | Human-readable | Diagnostics service | C0 → C1 | Preserve via adapter | Phase 15 |
| `python main.py --release-prep` | None | 0 | Human-readable | Release service | C0 → C1 | Preserve via adapter | Phase 18 |
| `python main.py --export-diagnostics` | `--export-format` | 0 | JSON/Markdown files | Diagnostics service | C0 → C1 | Preserve via adapter | Phase 15 |
| `python main.py --run-tests` | `--smoke-tests`, `--test-verbose` | 0/1 | Test results | CI pipeline | C0 | Preserve | Phase 2 |
| `python main.py --device` | None | 0 | Human-readable | Hardware detection service | C0 → C1 | Preserve via adapter | Phase 4 |
| `python main.py --seed INT` | `--seed` integer | 0 | Human-readable | Reproducibility service | C0 | Preserve | Phase 4 |
| `python main.py --mode prepare-data` | None | 0 | Human-readable | Dataset service | C0 → C1 | Preserve; Sovereign dataset service wraps | Phase 15 |
| `python main.py --mode train` | `--train-iters` | 0/1 | Human-readable + JSONL logs | Training job service | C0 → C1 | Preserve; Sovereign training job wraps | Phase 15 |
| `python main.py --mode train --train-iters N` | Integer | 0/1 | Human-readable + JSONL logs | Training job service | C0 → C1 | Preserve | Phase 15 |
| `python main.py --mode sample` | None | 0 | Generated text | Inference service | C0 → C1 | Preserve | Phase 15 |
| `python main.py --mode diagnostics` | None | 0 | Human-readable | Diagnostics service | C0 → C1 | Preserve | Phase 15 |
| `python main.py --resume-training` | `--train-iters` | 0/1 | Human-readable | Training job service | C0 → C1 | Preserve | Phase 15 |
| `python main.py --debug` | Combined with any command | Varies | Raw traceback | Debug mode flag | C0 | Preserve | Phase 2 |

---

## 3. Module Entry Points

The following `python -m` entry points must remain functional:

| Module | Purpose | Compat Class |
|---|---|---|
| `python -m src.train` | Direct training | C0 |
| `python -m src.inference` | Direct inference | C0 |
| `python -m src.diagnostics` | Direct diagnostics | C0 |
| `python -m src.data_prep` | Direct data pipeline | C0 |
| `python -m src.tokenizer_train` | Direct tokenizer training | C0 |
| `python -m src.shard_writer` | Direct shard generation | C0 |
| `python -m src.dataset` | Batch loader smoke test | C0 |
| `python -m src.checkpoint` | Direct checkpoint utilities | C0 |
| `python -m src.test_runner` | Test runner | C0 |
| `python -m src.release_prep` | Release preparation | C0 |

---

## 4. Key Python API Compatibility

| Symbol | Module | Classification | Migration Plan |
|---|---|---|---|
| `ForgeMindError` and all subclasses | `src.errors` | Public, preserved (C0) | Map to Sovereign error types in adapter |
| `LocalForgeConfig` | `src.model` | Public, preserved (C0) | Wrapped as Sovereign model profile |
| `LocalForgeSLM` | `src.model` | Public, preserved (C0) | Loaded via NanoText-Core runtime adapter |
| `get_batch()` | `src.dataset` | Public, preserved (C0) | Used directly by training adapter |
| `load_tokenizer()` / `save_tokenizer()` / `encode_text()` | `src.tokenizer_io` | Public, preserved (C0) | Used directly by tokenizer adapter |
| `save_training_checkpoint()` / `load_training_checkpoint()` | `src.checkpoint` | Public, preserved (C0) | Used directly by checkpoint adapter |
| `run_training_loop()` | `src.train` | Public, preserved (C1) | Wrapped by training job adapter |
| `run_sampled_generation()` | `src.inference` | Public, preserved (C1) | Wrapped by inference adapter |
| `run_unified_dashboard()` | `src.diagnostics` | Public, preserved (C1) | Wrapped by diagnostics adapter |
| `validate_cli_args()` | `src.cli_safety` | Internal, preserved (C0) | Used by CLI compatibility layer |
| `run_release_prep_check()` | `src.release_prep` | Internal, preserved (C1) | Wrapped by release service |
| `ensure_core_directories()` | `src.paths` | Internal, preserved (C0) | Used directly in initialization |

---

## 5. Known CLI Issues (from Step 1 Audit)

These are pre-existing issues to be resolved before or during Wave 2:

| Issue | Affected Commands | Severity | Resolution Plan |
|---|---|---|---|
| `charmap` UnicodeEncodeError on Windows | `--status`, `--dashboard`, `--check-config`, `--device`, `--release-prep` and others | High | Set `PYTHONUTF8=1` in process environment; fix in Phase 2 |
| `run_deep_health_checks` NameError | `--health-check`, `python -m src.diagnostics --health` | High | Fix call site in adapter before Phase 15 integration |
| Traceback leakage in error handler | `--dashboard --health-check`, `--train-iters 2` alone | Medium | Fix exception propagation in Phase 2 |

---

## 6. Future Sovereign CLI Pattern (Not Implemented in Step 6)

The following pattern may be used in a future phase for CLI coexistence:

```
# Legacy path (continues working throughout migration)
python main.py --mode train --train-iters 2

# Future Sovereign path (added later, does not replace legacy)
sovereign model-lab train --iters 2
```

The Sovereign CLI may wrap the legacy CLI during early migration phases. No Sovereign CLI is
created in Step 6 or Step 7.
