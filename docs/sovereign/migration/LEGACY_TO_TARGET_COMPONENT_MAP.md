# Legacy to Target Component Map

> **Status:** Confirmed for Phase 1 Step 6
> Based on Phase 1 Step 1 audit — only audited module paths are used.

---

## Compatibility Class Definitions

| Class | Meaning |
|---|---|
| C0 | Exact compatibility — behavior, format, command, or schema unchanged |
| C1 | Compatible through adapter — exposed via new adapter without changing legacy data |
| C2 | Compatible with versioned translation — read and translate in memory or approved reversible process |
| C3 | Controlled breaking change — allowed only with version bump, migration utility, backup, docs, tests, approval, rollback |
| C4 | Legacy read-only support — new system can read but does not create new artifacts in this format |
| C5 | Deprecated — supported temporarily with warnings and a removal plan |
| C6 | Removed — only after formal approval and verified replacement |

---

## Component Map

| ID | Legacy Subsystem | Current Module | Future Component | Migration Method | Compat Class | Owner Phase | Rollback Reference |
|---|---|---|---|---|---|---|---|
| LM-001 | CLI entry point | `main.py` | Sovereign CLI compatibility layer + ForgeMind adapter | Preserve in place; new CLI wraps via adapter | C0 → C1 | Phase 2 | `forgemind-legacy-v0.1.0` |
| LM-002 | Argument parser | `main.py:build_parser()` | Sovereign CLI compatibility layer | Preserve in place | C0 | Phase 2 | `forgemind-legacy-v0.1.0` |
| LM-003 | Console utilities | `src/console.py` | Preserved; backend outputs structured events instead | Preserve in place; adapter wraps for Sovereign backend | C1 | Phase 4 | `forgemind-legacy-v0.1.0` |
| LM-004 | Error hierarchy | `src/errors.py` | Sovereign backend error types; legacy errors mapped | Preserve; adapter translates to Sovereign error types | C1 | Phase 4 | `forgemind-legacy-v0.1.0` |
| LM-005 | Project paths | `src/paths.py` | Sovereign artifact store path registry | Preserve in place; Sovereign registers paths without moving | C0 → C1 | Phase 5 | `forgemind-legacy-v0.1.0` |
| LM-006 | Configuration loading | `src/config_loader.py` | ForgeMind Config Adapter + Sovereign configuration service | Preserve; adapter reads legacy JSON for Sovereign jobs | C1 | Phase 4 | `forgemind-legacy-v0.1.0` |
| LM-007 | Device selection | `src/device.py` | Sovereign hardware detection service | Preserve; adapter exposes device info to Sovereign Core | C1 | Phase 6 | `forgemind-legacy-v0.1.0` |
| LM-008 | Seed utilities | `src/seed.py` | Sovereign reproducibility service | Preserve in place | C0 | Phase 14 | `forgemind-legacy-v0.1.0` |
| LM-009 | Data cleaning pipeline | `src/data_prep.py` | Dataset service + ForgeMind Dataset Adapter | Preserve; adapter exposes pipeline as Sovereign job | C1 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-010 | BPE tokenizer training | `src/tokenizer_train.py` | Tokenizer service + ForgeMind Tokenizer Adapter | Preserve; adapter exposes as Sovereign job | C1 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-011 | Tokenizer serialization | `src/tokenizer_io.py:save_tokenizer()` | Tokenizer service | Preserve; adapter uses existing save/load | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-012 | Tokenizer loading | `src/tokenizer_io.py:load_tokenizer()` | Tokenizer service | Preserve | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-013 | Token encoding | `src/tokenizer_io.py:encode_text()` | Tokenizer service | Preserve | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-014 | Token decoding | `src/tokenizer_io.py` (tokenizer.decode) | Tokenizer service | Preserve | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-015 | Binary shard generation | `src/shard_writer.py` | Dataset service + ForgeMind Shard Adapter | Preserve; adapter exposes as Sovereign job | C1 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-016 | Shard loading | `src/dataset.py:open_token_memmap()` | Dataset service | Preserve | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-017 | NumPy memmap dataset | `src/dataset.py` | Dataset service | Preserve | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-018 | Batch loader | `src/dataset.py:get_batch()` | Training job service | Preserve | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-019 | Model configuration | `src/model.py:LocalForgeConfig` | NanoText-Core model config; Sovereign model profile | Preserve exactly; model profile wraps config | C1 | Phase 14/15 | `forgemind-legacy-v0.1.0` |
| LM-020 | Token embeddings | `src/model.py` (embedding table) | NanoText-Core runtime (via adapter) | Preserve | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-021 | Positional encoding | `src/model.py` (position embedding) | NanoText-Core runtime | Preserve | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-022 | Causal attention | `src/model.py:CausalSelfAttention` | NanoText-Core runtime | Preserve | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-023 | MLP block | `src/model.py:MLP` | NanoText-Core runtime | Preserve | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-024 | Transformer blocks | `src/model.py:TransformerBlock` | NanoText-Core runtime | Preserve | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-025 | NanoText-Core model | `src/model.py:LocalForgeSLM` | NanoText-Core Runtime adapter | Preserve exactly; adapter loads model | C1 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-026 | Training loop | `src/train.py:run_training_loop()` | Training job service + ForgeMind Training Adapter | Preserve; adapter exposes as cancellable job | C1 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-027 | Validation loop | `src/train.py:run_validation_loop()` | Training job service | Preserve | C1 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-028 | Optimizer setup | `src/train.py:create_optimizer()` | Training job service | Preserve | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-029 | LR scheduler | `src/train.py` (cosine LR) | Training job service | Preserve | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-030 | Gradient handling | `src/train.py` (grad accum + clip) | Training job service | Preserve | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-031 | Checkpoint saving | `src/checkpoint.py:save_training_checkpoint()` | Checkpoint registry + ForgeMind Checkpoint Adapter | Preserve; adapter exposes to Sovereign | C1 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-032 | Checkpoint loading | `src/checkpoint.py:load_training_checkpoint()` | Checkpoint registry | Preserve | C1 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-033 | Resume training | `src/checkpoint.py:maybe_resume_training()` | Training job service | Preserve | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-034 | Inference setup | `src/inference.py:run_inference_setup_check()` | Local inference service + ForgeMind Inference Adapter | Preserve; adapter exposes as Sovereign job | C1 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-035 | Sampling | `src/inference.py` (temp/top-k/top-p/rep) | Local inference service | Preserve | C0 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-036 | Streaming output | `src/inference.py:stream_token_output()` | Local inference service | Preserve; streaming events forwarded to Sovereign | C1 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-037 | Interactive mode | `src/inference.py:run_interactive_prompt_mode()` | Desktop Model Lab UI (future) + CLI coexistence | Preserve CLI path; desktop wraps via adapter later | C1 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-038 | Status dashboard | `src/diagnostics.py:run_unified_dashboard()` | Diagnostics service + ForgeMind Diagnostics Adapter | Preserve; adapter exposes structured status | C1 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-039 | Health checks | `src/diagnostics.py` (run_deep_health_checks — known broken) | Diagnostics service | Fix NameError in adapter; preserve underlying logic | C1 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-040 | Repair suggestions | `src/diagnostics.py:run_repair_plan()` | Diagnostics service | Preserve | C1 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-041 | Diagnostics export | `src/diagnostics.py:run_diagnostics_export()` | Diagnostics service | Preserve | C1 | Phase 15 | `forgemind-legacy-v0.1.0` |
| LM-042 | Test runner | `src/test_runner.py` | Testing infrastructure | Preserve in place; CI layer wraps | C0 | Phase 2 | `forgemind-legacy-v0.1.0` |
| LM-043 | Smoke tests | `tests/test_cli_smoke.py` | Compatibility test suite | Preserve all tests; fix known failures | C0 | Phase 2 | `forgemind-legacy-v0.1.0` |
| LM-044 | CLI conflict validation | `src/cli_safety.py` | CLI compatibility layer | Preserve | C0 | Phase 2 | `forgemind-legacy-v0.1.0` |
| LM-045 | Release preparation | `src/release_prep.py` | Release service | Preserve; Sovereign release extends this | C1 | Phase 18 | `forgemind-legacy-v0.1.0` |
| LM-046 | Documentation | `docs/` | Sovereign docs + legacy docs preserved | Preserve all docs under docs/legacy/ | C0 | Phase 2 | `forgemind-legacy-v0.1.0` |
| LM-047 | Runtime artifacts | `data/`, `checkpoints/`, `logs/` | Artifact store (registered without relocation) | Register paths; do not move until Phase 5+ with approval | C0 | Phase 5 | `forgemind-legacy-v0.1.0` |
| LM-048 | Privacy guidance | `docs/SAFETY_AND_PRIVACY.md` | Sovereign safety documentation | Preserve; Sovereign extends | C0 | Phase 2 | `forgemind-legacy-v0.1.0` |
| LM-049 | Configuration schemas | `config/*.json` | Sovereign configuration service reads legacy schemas | Preserve exactly; schema_version added in future | C0 → C2 | Phase 5 | `forgemind-legacy-v0.1.0` |

---

## Components Requiring Further Audit

| ID | Component | Issue | Required Before |
|---|---|---|---|
| LM-039 | Health checks | `run_deep_health_checks` NameError — logic may exist but call site broken | Phase 15 adapter implementation |
| LM-037 | Interactive mode | Requires real TTY — desktop wrapper behavior TBD | Phase 15 Model Lab UI design |

---

## No Orphaned Components

All 49 audited legacy components have a defined migration outcome. No component is unaccounted for.
